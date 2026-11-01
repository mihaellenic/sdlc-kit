"""Local benchmark tests; no paid model requests."""
import importlib.util
import json
import os
from pathlib import Path
import tempfile
import unittest
import subprocess
import sys
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location('benchmark', ROOT / 'benchmarks/runner.py')
bench = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(bench)


class IsolationTests(unittest.TestCase):
    def test_native_model_reference_normalization(self):
        self.assertEqual(bench.native_model('openai/example#fast'),
                         {'providerID':'openai', 'model':'example', 'variant':'fast'})

    def test_environment_does_not_inherit_personal_settings_or_secrets(self):
        with tempfile.TemporaryDirectory() as tmp:
            env = bench.isolated_env(Path(tmp), {'PATH': '/usr/bin', 'HOME': '/personal',
                'OPENAI_API_KEY': 'secret', 'OPENCODE_CONFIG': '/personal/config',
                'GIT_CONFIG_GLOBAL': '/personal/git', 'HTTP_PROXY': 'secret'})
            self.assertEqual(set(env) & {'OPENAI_API_KEY', 'OPENCODE_CONFIG', 'HTTP_PROXY'}, set())
            self.assertEqual(env['GIT_CONFIG_GLOBAL'], os.devnull)
            self.assertEqual(env['OPENCODE_DISABLE_PROJECT_CONFIG'], '1')
            self.assertEqual(env['HOME'], str(Path(tmp) / 'home'))
            self.assertTrue(env['TMPDIR'].startswith(tmp))

    def test_ancestor_configuration_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'opencode.jsonc').write_text('{}')
            with self.assertRaisesRegex(bench.BenchmarkError, 'ancestor'):
                bench.check_ancestors(root / 'run/workspace')

    def test_prepared_run_is_fresh_and_complete(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = bench.prepare(Path(tmp), ROOT, 'openai/example')
            self.assertTrue((run / 'workspace/task_api.py').is_file())
            self.assertTrue((run / 'workspace/.opencode/contracts/lifecycle.md').is_file())
            config = json.loads((run / 'config/opencode/opencode.json').read_text())
            self.assertEqual(config['skills'], [str(run / 'workspace/.opencode/skills')])
            self.assertEqual(len(list((run / 'workspace/.opencode/skills').glob('*/SKILL.md'))), 6)
            second = bench.prepare(Path(tmp), ROOT, 'openai/example')
            self.assertNotEqual(run, second)

    def test_fixture_baseline_passes_but_feature_acceptance_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = bench.prepare(Path(tmp), ROOT, 'openai/example')
            results = bench.evaluate(run)
            self.assertEqual(results['baseline']['returncode'], 0)
            self.assertNotEqual(results['acceptance']['returncode'], 0)

    def test_evaluator_rejects_symlinked_source(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = bench.prepare(Path(tmp), ROOT, 'openai/example')
            source = run / 'workspace/task_api.py'
            source.unlink()
            source.symlink_to(ROOT / 'README.md')
            with self.assertRaisesRegex(bench.BenchmarkError, 'symlink'):
                bench.evaluate(run)

    def test_effective_config_contamination_is_blocked(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = bench.prepare(Path(tmp), ROOT, 'openai/example')
            api = SimpleNamespace(call=lambda *args:[{'type':'document',
                'path':'/personal/opencode.json','info':{'plugins':['unexpected']}}])
            server = SimpleNamespace(api=api, binary='unused', info={'version':'2.2.5'})
            paths = '\n'.join(f'{k} {run / k}' for k in
                ('home','data','cache','config','state','tmp','db','log','bin','repos'))
            with patch.object(bench, 'command', return_value={'returncode':0,'output':paths}):
                with self.assertRaisesRegex(bench.BenchmarkError, 'unexpected effective configuration'):
                    bench.preflight(server, run, {})

    def test_paid_execution_requires_explicit_opt_in(self):
        result = subprocess.run([sys.executable, str(ROOT / 'benchmarks/runner.py'),
                                 'run', '--model', 'openai/example'], capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        self.assertIn('requires --allow-paid', result.stderr)

    def test_process_timeout_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = bench.command([sys.executable, '-c', 'import time; time.sleep(30)'],
                                   tmp, bench.isolated_env(Path(tmp), os.environ), timeout=0.02)
            self.assertIsNone(result['returncode'])
            self.assertEqual(result['error'], 'timeout')


class UsageTests(unittest.TestCase):
    def message(self, id='a', **extra):
        return dict(id=id, type='assistant', model={'providerID':'openai','id':'example'},
                    content=[{'type':'tool','id':'t','name':'read','state':{'type':'completed'}}], **extra)

    def test_missing_usage_is_unknown_not_zero(self):
        usage = bench.summarize([self.message()])
        self.assertIsNone(usage['tokens']['input'])
        self.assertIsNone(usage['cost_usd'])
        self.assertEqual(usage['model_steps'], 1)
        self.assertEqual(usage['tool_calls'], 1)

    def test_deduplication_and_partial_usage(self):
        message = self.message(tokens={'input':10,'output':2,'reasoning':1,
                                      'cache':{'read':5,'write':0}}, cost=0.01)
        usage = bench.summarize([message, message])
        self.assertEqual(usage['tokens']['input'], 10)
        self.assertEqual(usage['cost_usd'], 0.01)
        self.assertEqual(usage['model_steps'], 1)
        partial = bench.summarize([message, self.message(id='b')])
        self.assertIsNone(partial['cost_usd'])
        self.assertEqual(partial['tokens']['output'], 2)
        self.assertEqual(partial['unmeasured']['output'], 1)
        self.assertEqual(partial['unmeasured']['cost'], 1)
        self.assertEqual(partial['observed_cost_usd'], 0.01)

    def test_tool_failure_is_read_from_status_or_type(self):
        def tool(key):
            return {'type':'tool','id':key,'name':'shell','state':{key:'error'}}
        message = self.message()
        message['content'] = [tool('status'), tool('type'), {'type':'tool','id':'ok','name':'read',
                                                              'state':{'status':'completed'}}]
        usage = bench.summarize([message])
        self.assertEqual((usage['tool_calls'], usage['tool_failures']), (3, 2))

    def test_empty_run_usage_unknown(self):
        self.assertIsNone(bench.summarize([])['cost_usd'])
        self.assertIsNone(bench.summarize([])['observed_cost_usd'])

    def test_invalid_usage_is_not_accepted(self):
        self.assertIsNone(bench.summarize([self.message(cost=float('nan'))])['cost_usd'])

    def test_compaction_usage_is_not_lost(self):
        compact = self.message(id='compact', tokens={'input':8,'output':3,'reasoning':0,
            'cache':{'read':0,'write':0}}, cost=0.02)
        compact['type'] = 'compaction'
        compact['status'] = 'completed'
        usage = bench.summarize([compact])
        self.assertEqual(usage['model_steps'], 0)
        self.assertEqual(usage['compactions'], 1)
        self.assertEqual(usage['cost_usd'], 0.02)
        self.assertEqual(usage['tokens']['input'], 8)


class PaginationTests(unittest.TestCase):
    def test_all_message_pages_are_collected(self):
        api = bench.API('http://unused', 'unused', {}, ROOT)
        pages = [{'data':[{'id':'a','type':'user'}], 'cursor':{'next':'next-page'}},
                 {'data':[{'id':'b','type':'idle'}], 'cursor':{'next':None}}]
        with patch.object(api, 'call', side_effect=pages) as call:
            messages = api.messages('ses_test')
        self.assertEqual([m['id'] for m in messages], ['a','b'])
        self.assertIn('cursor=next-page', call.call_args.args[1])
        self.assertNotIn('order=', call.call_args.args[1])

    def test_repeated_cursor_is_blocked(self):
        api = bench.API('http://unused', 'unused', {}, ROOT)
        with patch.object(api, 'call', return_value={'data':[], 'cursor':{'next':'same'}}):
            with self.assertRaisesRegex(bench.BenchmarkError, 'repeated message pagination'):
                api.messages('ses_test')


class AnswerTests(unittest.TestCase):
    def test_scripted_execution_mode(self):
        field = {'key':'mode','type':'string','title':'Execution mode',
                 'options':[{'label':'In-line','value':'inline'}, {'label':'Delegated','value':'delegated'}]}
        self.assertEqual(bench.scripted_answer(field), 'inline')

    def test_unknown_question_is_not_silently_approved(self):
        self.assertIsNone(bench.scripted_answer({'key':'x','type':'boolean','title':'May I install packages?'}))

    def test_ai_answer_validation_rejects_extra_fields_and_bad_options(self):
        fields = [{'key':'x','type':'string','options':[{'label':'Yes','value':'yes'}]}]
        with self.assertRaises(bench.BenchmarkError):
            bench.validate_answer(fields, {'x':'no'})
        with self.assertRaises(bench.BenchmarkError):
            bench.validate_answer(fields, {'x':'yes','other':'invented'})


class FakeAPI:
    """Protocol double: produces deterministic messages, never calls a provider."""
    def __init__(self, run, mode='success'):
        self.run, self.mode, self.sessions, self.prompts = run, mode, {}, []

    def messages(self, session):
        return self.sessions[session]

    def call(self, method, path, body=None):
        if path == '/api/session' and method == 'POST':
            sid = 'ses_' + str(len(self.sessions))
            self.sessions[sid] = []
            return {'data':{'id':sid}}
        if path.endswith('/prompt'):
            sid = path.split('/')[3]
            self.prompts.append(body['text'])
            mid = 'msg_' + str(len(self.prompts))
            self.sessions[sid].append({'id':mid,'type':'user','content':[]})
            if self.mode == 'timeout':
                return {'data':{'id':mid}}
            text = 'Done'
            if 'Run ONLY the sdlc-' in body['text']:
                phase = body['text'].split('Run ONLY the sdlc-')[1].split()[0].rstrip('.')
                if phase in bench.ARTIFACTS and self.mode != 'missing_artifact':
                    folder = self.run / 'workspace/.sdlc/task-filtering'
                    folder.mkdir(parents=True, exist_ok=True)
                    (folder / bench.ARTIFACTS[phase]).write_text('# Artifact\n- Status: complete\n')
                if phase == 'execute':
                    source = self.run / 'workspace/task_api.py'
                    source.write_text(source.read_text().replace('from urllib.parse import urlsplit',
                        'from urllib.parse import urlsplit, parse_qs').replace(
                        "return 200, list(self.tasks)",
                        "values = parse_qs(urlsplit(url).query, keep_blank_values=True)\n"
                        "            if 'status' not in values:\n                return 200, list(self.tasks)\n"
                        "            status = values['status'][0]\n"
                        "            if status not in ('open', 'done'):\n                return 400, {'error':'invalid'}\n"
                        "            return 200, [t for t in self.tasks if t['status'] == status]"))
                if phase == 'define' and self.mode == 'source_edit_in_define':
                    (self.run / 'workspace/README.md').write_text('Unauthorized source edit')
                if phase == 'execute' and self.mode == 'delete_prior_artifact':
                    (self.run / 'workspace/.sdlc/task-filtering/definition.md').unlink()
            message = {'id':mid + '_a','type':'assistant','model':{'providerID':'openai','id':'example'},
                'time':{'completed':1}, 'content':[{'type':'text','text':text}],
                'tokens':{'input':10,'output':2,'reasoning':0,'cache':{'read':0,'write':0}}, 'cost':0.01}
            if self.mode == 'missing_cost':
                message.pop('cost')
            self.sessions[sid] += [message, {'id':mid + '_i','type':'idle','outcome':'succeeded'}]
            return {'data':{'id':mid}}
        if path.endswith('/form') or path.endswith('/permission'):
            return {'data':[]}
        if path.endswith('/interrupt'):
            return {'data':{}}
        raise AssertionError((method, path, body))


class WorkflowTests(unittest.TestCase):
    def args(self, **overrides):
        return SimpleNamespace(**(dict(action='run', backend='opencode', use_opencode_auth=False, model='openai/example', responder_model=None,
            timeout=5, max_steps=100, max_clarifications=2, max_cost_usd=2,
            ) | overrides))

    def test_phase_usage_includes_telemetry_that_arrives_after_the_phase_ended(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = bench.prepare(Path(tmp), ROOT, 'openai/example')
            workflow = bench.Workflow(FakeAPI(run), run, self.args())
            workflow.run_phases()
            first = workflow.phases[0]
            sid = next(iter(workflow.records))
            owned = {pair[1] for pair in first['message_ids']}
            late = next(m for m in workflow.records[sid] if m['id'] in owned and m['type'] == 'assistant')
            late.pop('tokens', None)
            late.pop('cost', None)
            workflow.refresh_phase_usage()
            self.assertIsNone(workflow.phases[0]['workflow_usage']['tokens']['input'])
            late['tokens'] = {'input': 7, 'output': 1, 'reasoning': 0, 'cache': {'read': 0, 'write': 0}}
            late['cost'] = 0.5
            workflow.refresh_phase_usage()
            usage = workflow.phases[0]['workflow_usage']
            self.assertEqual((usage['model_steps'], usage['tokens']['input'], usage['cost_usd']), (1, 7, 0.5))
            self.assertEqual(workflow.phases[1]['workflow_usage']['model_steps'], 1)

    def test_all_phases_and_external_evaluation(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = bench.prepare(Path(tmp), ROOT, 'openai/example')
            api = FakeAPI(run)
            workflow = bench.Workflow(api, run, self.args())
            workflow.run_phases()
            self.assertEqual(len(workflow.phases), 6)
            self.assertEqual(len(api.prompts), 6)
            self.assertEqual(workflow.usage('workflow')['model_steps'], 6)
            self.assertEqual(workflow.usage('responder')['model_steps'], 0)
            results = bench.evaluate(run)
            self.assertEqual(results['acceptance']['returncode'], 0)
            self.assertEqual(results['baseline']['returncode'], 0)

    def test_step_limit_blocks_progress(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = bench.prepare(Path(tmp), ROOT, 'openai/example')
            workflow = bench.Workflow(FakeAPI(run), run, self.args(max_steps=1))
            with self.assertRaisesRegex(bench.BenchmarkError, 'step limit'):
                workflow.run_phases()
            self.assertEqual(len(workflow.api.prompts), 1)

    def test_missing_cost_blocks_paid_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = bench.prepare(Path(tmp), ROOT, 'openai/example')
            workflow = bench.Workflow(FakeAPI(run, 'missing_cost'), run, self.args())
            with self.assertRaisesRegex(bench.BenchmarkError, 'cost telemetry'):
                workflow.run_phases()

    def test_timeout_does_not_claim_completion(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = bench.prepare(Path(tmp), ROOT, 'openai/example')
            workflow = bench.Workflow(FakeAPI(run, 'timeout'), run, self.args(timeout=0.01))
            with self.assertRaisesRegex(bench.BenchmarkError, 'timeout'):
                workflow.run_phases()
            self.assertEqual(workflow.phases, [])

    def test_unresolved_question_does_not_pass_missing_artifact(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = bench.prepare(Path(tmp), ROOT, 'openai/example')
            workflow = bench.Workflow(FakeAPI(run, 'missing_artifact'), run, self.args())
            with self.assertRaises(bench.BenchmarkError):
                workflow.run_phases()

    def test_final_diff_includes_new_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = bench.prepare(Path(tmp), ROOT, 'openai/example')
            (run / 'workspace/test_filter.py').write_text('# new test\n')
            bench.save_diff(run)
            self.assertIn('after/test_filter.py', (run / 'final.diff').read_text())

    def test_report_is_preserved_when_server_startup_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = bench.prepare(Path(tmp), ROOT, 'openai/example')
            with patch.object(bench, 'Server', side_effect=bench.BenchmarkError('startup failed')):
                report = bench.execute_run(run, 'unused', {}, self.args())
            self.assertEqual(report['outcome'], 'blocked')
            self.assertEqual(report['reason'], 'startup failed')
            self.assertEqual(json.loads((run / 'report.json').read_text())['outcome'], 'blocked')

    def test_full_protocol_double_run_writes_metrics_and_acceptance(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = bench.prepare(Path(tmp), ROOT, 'openai/example')
            api = FakeAPI(run)
            with patch.object(bench, 'Server') as server, \
                    patch.object(bench, 'preflight', return_value={'model_calls':0}):
                server.return_value.__enter__.return_value = SimpleNamespace(api=api)
                report = bench.execute_run(run, 'unused', {}, self.args())
            self.assertEqual(report['outcome'], 'passed')
            self.assertEqual(report['workflow_usage']['model_steps'], 6)
            self.assertEqual(report['evaluation']['acceptance']['returncode'], 0)
            self.assertEqual(len(report['phases']), 6)
            self.assertEqual([p['workflow_usage']['model_steps'] for p in report['phases']], [1] * 6)
            self.assertEqual(report['phases'][0]['workflow_usage']['models'], ['openai/example'])
            self.assertEqual(report['phases'][0]['responder_usage']['model_steps'], 0)
            self.assertIn('status_tracking', report)
            self.assertTrue((run / 'final.diff').read_text())
            self.assertGreater(report['elapsed_seconds'], 0)

    def test_runner_abort_message_is_not_a_step_or_missing_telemetry(self):
        def step(i, **extra):
            return {'id': f'm{i}', 'type': 'assistant', 'cost': 0.01, 'content': [],
                    'tokens': {'input': 1, 'output': 1, 'reasoning': 0, 'cache': {'read': 0, 'write': 0}},
                    'model': {'providerID': 'p', 'id': 'm'}, **extra}
        aborted = {'id': 'x', 'type': 'assistant', 'content': [], 'model': {'providerID': 'p', 'id': 'm'},
                   'error': {'type': 'aborted', 'message': 'Step interrupted'}}
        usage = bench.summarize([step(1), step(2), aborted])
        self.assertEqual((usage['model_steps'], usage['tokens']['input'], usage['cost_usd']), (2, 2, 0.02))

    def test_scripted_form_reply_records_provenance(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = bench.prepare(Path(tmp), ROOT, 'openai/example')
            api = FakeAPI(run)
            workflow = bench.Workflow(api, run, self.args())
            form = {'id':'form_test','title':'Execution mode', 'fields':[{'key':'mode',
                'type':'string','title':'Execution mode',
                'options':[{'value':'inline','label':'In-line'}]}]}
            with patch.object(api, 'call', return_value=None) as call:
                workflow.answer_form('ses_test', form)
            self.assertEqual(call.call_args.args[2], {'answer':{'mode':'inline'}})
            self.assertEqual(workflow.answers[0]['source'], 'scripted')

    def test_ai_form_reply_uses_only_unknown_fields(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = bench.prepare(Path(tmp), ROOT, 'openai/example')
            api = FakeAPI(run)
            workflow = bench.Workflow(api, run, self.args())
            form = {'id':'form_test','title':'Filter behavior', 'fields':[{
                'key':'status','type':'string','title':'Valid statuses?'}]}
            with patch.object(workflow, 'ai_answer', return_value={'answer':{'status':'open, done'}}), \
                    patch.object(api, 'call', return_value=None):
                workflow.answer_form('ses_test', form)
            self.assertEqual(workflow.answers[0]['answer'], {'status':'open, done'})
            self.assertEqual(workflow.answers[0]['source'], 'ai')

    def test_responder_cannot_execute_tools(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = bench.prepare(Path(tmp), ROOT, 'openai/example')
            api = FakeAPI(run)
            workflow = bench.Workflow(api, run, self.args())
            sid = workflow.new_session('responder')
            original = api.messages
            def with_tool(session):
                messages = original(session)
                for m in messages:
                    if m['type'] == 'assistant':
                        m['content'] = [{'type':'tool','name':'read','state':{'type':'error'}}]
                return messages
            api.messages = with_tool
            with self.assertRaisesRegex(bench.BenchmarkError, 'responder attempted tool'):
                workflow.drive(sid, 'Answer only from facts')

    def test_source_mutation_outside_execute_is_detected(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = bench.prepare(Path(tmp), ROOT, 'openai/example')
            workflow = bench.Workflow(FakeAPI(run, 'source_edit_in_define'), run, self.args())
            with self.assertRaisesRegex(bench.BenchmarkError, 'outside execute'):
                workflow.run_phases()

    def test_missing_prior_artifact_blocks_final_success(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = bench.prepare(Path(tmp), ROOT, 'openai/example')
            workflow = bench.Workflow(FakeAPI(run, 'delete_prior_artifact'), run, self.args())
            with self.assertRaisesRegex(bench.BenchmarkError, 'final artifact'):
                workflow.run_phases()

    def test_malformed_assistant_content_is_rejected(self):
        with self.assertRaises(bench.BenchmarkError):
            bench.validate_messages([{'id':'a','type':'assistant','content':'not a list'}])

    def test_actual_ai_answer_session_is_separate(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = bench.prepare(Path(tmp), ROOT, 'openai/example')
            api = FakeAPI(run)
            workflow = bench.Workflow(api, run, self.args())
            original = api.messages
            def answer(session):
                messages = original(session)
                for message in messages:
                    if message['type'] == 'assistant':
                        message['content'] = [{'type':'text','text':'{"answer":{"status":"open, done"}}'}]
                return messages
            api.messages = answer
            result = workflow.ai_answer({'title':'Valid statuses?'}, '{"answer":{}}')
            self.assertEqual(result['answer']['status'], 'open, done')
            self.assertEqual(workflow.usage('responder')['model_steps'], 1)
            self.assertEqual(workflow.usage('workflow')['model_steps'], 0)


FAKE_CLAUDE = """#!/usr/bin/env python3
import json, sys, uuid
argv = sys.argv[1:]
if argv[:2] == ['auth', 'status']:
    print(json.dumps({'loggedIn': True, 'authMethod': 'claude.ai'}))
    raise SystemExit(0)
prompt = sys.stdin.read()
json.dump({'argv': argv, 'prompt': prompt}, open(__import__('os').environ['FAKE_CLAUDE_LOG'], 'a'))
open(__import__('os').environ['FAKE_CLAUDE_LOG'], 'a').write('\\n')
model = argv[argv.index('--model') + 1]
skills = ['sdlc-' + p for p in ('define', 'assess', 'strategize', 'execute', 'verify', 'status')]
init = {'type': 'system', 'subtype': 'init', 'model': 'claude-' + model + '-5-5', 'apiKeySource': 'none',
        'tools': [], 'mcp_servers': [], 'skills': skills}
usage = {'input_tokens': 2, 'output_tokens': 3, 'cache_read_input_tokens': 5, 'cache_creation_input_tokens': 7}
mid = uuid.uuid4().hex
events = [init,
    {'type': 'assistant', 'message': {'id': mid, 'model': init['model'], 'content': [{'type': 'thinking'}]}},
    {'type': 'assistant', 'message': {'id': mid, 'model': init['model'], 'content': [
        {'type': 'tool_use', 'id': 't1', 'name': 'Bash', 'input': {}}, {'type': 'text', 'text': 'done'}]}},
    {'type': 'user', 'message': {'content': [{'type': 'tool_result', 'tool_use_id': 't1', 'is_error': True}]}},
    {'type': 'result', 'subtype': 'success', 'is_error': False, 'result': 'done', 'num_turns': 1,
     'total_cost_usd': 0.25, 'usage': usage, 'permission_denials': [{'tool_name': 'Bash'}]}]
print('\\n'.join(json.dumps(e) for e in events))
"""


class ClaudeBackendTests(unittest.TestCase):
    def fake(self, tmp):
        binary = Path(tmp) / 'claude'
        binary.write_text(FAKE_CLAUDE)
        binary.chmod(0o755)
        return str(binary), Path(tmp) / 'calls.log'

    def args(self, **overrides):
        return SimpleNamespace(**(dict(action='run', backend='claude', model='sonnet', responder_model=None,
            timeout=30, max_steps=100, max_clarifications=2, max_cost_usd=2) | overrides))

    def test_prepare_pins_kit_under_claude_layout_and_writes_no_opencode_config(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = bench.prepare(Path(tmp), ROOT, 'sonnet', 'claude')
            self.assertEqual(len(list((run / 'workspace/.claude/skills').glob('*/SKILL.md'))), 6)
            self.assertTrue((run / 'workspace/.claude/contracts/lifecycle.md').is_file())
            self.assertFalse((run / 'workspace/.opencode').exists())
            self.assertFalse((run / 'config/opencode/opencode.json').exists())
            self.assertEqual(bench.source_tree(run / 'workspace').keys() & {'.claude/skills/sdlc-define/SKILL.md'}, set())
            with self.assertRaisesRegex(bench.BenchmarkError, 'model must be'):
                bench.prepare(Path(tmp), ROOT, 'openai/gpt', 'claude')

    def test_environment_drops_api_keys_and_parent_session_markers(self):
        env = bench.claude_env({'PATH': '/bin', 'HOME': '/me', 'ANTHROPIC_API_KEY': 'k', 'CLAUDECODE': '1',
                                'CLAUDE_CODE_SESSION_ID': 'x', 'CLAUDE_CODE_OAUTH_TOKEN': 'subscription'})
        self.assertEqual(env, {'PATH': '/bin', 'HOME': '/me', 'CLAUDE_CODE_OAUTH_TOKEN': 'subscription'})

    def test_model_alias_and_full_id_matching(self):
        self.assertTrue(bench.claude_model_matches('sonnet', 'claude-sonnet-5-5'))
        self.assertTrue(bench.claude_model_matches('claude-sonnet-5-5[1m]', 'claude-sonnet-5-5'))
        self.assertFalse(bench.claude_model_matches('claude-sonnet-5-5', 'claude-haiku-5-5'))
        self.assertFalse(bench.claude_model_matches('sonnet', 'claude-haiku-5-5'))

    def test_stream_events_merge_into_one_step_with_failed_tool_counted(self):
        events = [{'type': 'assistant', 'message': {'id': 'm', 'model': 'claude-x', 'content': [{'type': 'thinking'}]}},
                  {'type': 'assistant', 'message': {'id': 'm', 'model': 'claude-x', 'content': [
                      {'type': 'tool_use', 'id': 't', 'name': 'Read'}]}},
                  {'type': 'user', 'message': {'content': [{'type': 'tool_result', 'tool_use_id': 't', 'is_error': True}]}}]
        summary = bench.claude_summary(bench.validate_messages(bench.claude_messages(events)), [])
        self.assertEqual((summary['model_steps'], summary['tool_calls'], summary['tool_failures']), (1, 1, 1))
        self.assertIsNone(summary['tokens']['input'])
        self.assertIsNone(summary['cost_usd'])

    def test_usage_comes_from_result_events_and_partial_telemetry_is_null(self):
        full = {'usage': {'input_tokens': 1, 'output_tokens': 2, 'cache_read_input_tokens': 3,
                          'cache_creation_input_tokens': 4}, 'total_cost_usd': 0.5}
        summary = bench.claude_summary([], [full, full])
        self.assertEqual(summary['tokens'], {'input': 2, 'output': 4, 'reasoning': None, 'cache_read': 6, 'cache_write': 8})
        self.assertEqual(summary['cost_usd'], 1.0)
        partial = bench.claude_summary([], [full, {'usage': None}])
        self.assertIsNone(partial['cost_usd'])
        self.assertEqual(partial['observed_cost_usd'], 0.5)
        self.assertEqual(partial['tokens']['input'], 1)
        self.assertEqual((partial['unmeasured']['input'], partial['unmeasured']['cost']), (1, 1))

    def test_preflight_requires_subscription_login(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = bench.prepare(Path(tmp), ROOT, 'sonnet', 'claude')
            binary, _ = self.fake(tmp)
            self.assertEqual(bench.claude_preflight(binary, {}, run, Path(tmp) / 'nohome')['model_calls'], 0)
            with patch.object(bench, 'command', return_value={'returncode': 0, 'output': '{"loggedIn": false}'}):
                with self.assertRaisesRegex(bench.BenchmarkError, 'not logged in'):
                    bench.claude_preflight(binary, {}, run, Path(tmp) / 'nohome')

    def test_installed_skill_that_differs_from_bundle_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = bench.prepare(Path(tmp), ROOT, 'sonnet', 'claude')
            home = Path(tmp) / 'home/.claude'
            for name in ('skills', 'contracts', 'adapters'):
                import shutil
                shutil.copytree(run / 'workspace/.claude' / name, home / name)
            bench.check_claude_skill_scope(run, home)
            (home / 'skills/sdlc-define/SKILL.md').write_text('stale')
            with self.assertRaisesRegex(bench.BenchmarkError, 'would shadow'):
                bench.check_claude_skill_scope(run, home)

    def test_workflow_turn_uses_subscription_flags_and_resumes_session(self):
        with tempfile.TemporaryDirectory() as tmp:
            binary, log = self.fake(tmp)
            run = bench.prepare(Path(tmp) / 'out', ROOT, 'sonnet', 'claude')
            workflow = bench.ClaudeWorkflow(binary, dict(os.environ, FAKE_CLAUDE_LOG=str(log)), run, self.args())
            sid = workflow.new_session('workflow')
            self.assertEqual(workflow.drive(sid, 'first'), 'done')
            workflow.drive(sid, 'second')
            first, second = [json.loads(line) for line in log.read_text().splitlines()]
            self.assertEqual(first['prompt'], 'first')
            self.assertEqual(first['argv'][first['argv'].index('--session-id') + 1], sid)
            self.assertEqual(second['argv'][second['argv'].index('--resume') + 1], sid)
            self.assertEqual(first['argv'][-2:], ['--tools', bench.CLAUDE_TOOLS])
            self.assertNotIn('--bare', first['argv'])
            usage = workflow.usage('workflow')
            self.assertEqual((usage['model_steps'], usage['tool_failures'], usage['permission_denials']), (2, 2, 2))
            self.assertEqual(usage['cost_usd'], 0.5)
            self.assertEqual(workflow.init[sid]['apiKeySource'], 'none')

    def test_responder_gets_no_tools_skills_or_persisted_session(self):
        with tempfile.TemporaryDirectory() as tmp:
            binary, log = self.fake(tmp)
            run = bench.prepare(Path(tmp) / 'out', ROOT, 'sonnet', 'claude')
            workflow = bench.ClaudeWorkflow(binary, dict(os.environ, FAKE_CLAUDE_LOG=str(log)), run, self.args())
            argv = workflow.turn_args(workflow.new_session('responder'), 1.0)
            self.assertEqual(argv[-2:], ['--tools', ''])
            self.assertIn('--disable-slash-commands', argv)
            self.assertIn('--no-session-persistence', argv)
            self.assertNotIn('--allowedTools', argv)

    def test_api_key_billing_and_budget_overrun_block_the_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            binary, log = self.fake(tmp)
            run = bench.prepare(Path(tmp) / 'out', ROOT, 'sonnet', 'claude')
            env = dict(os.environ, FAKE_CLAUDE_LOG=str(log))
            budget = bench.ClaudeWorkflow(binary, env, run, self.args(max_cost_usd=0.25))
            with self.assertRaisesRegex(bench.BenchmarkError, 'budget'):
                budget.drive(budget.new_session('workflow'), 'go')
            wrong = bench.ClaudeWorkflow(binary, env, run, self.args(model='claude-haiku-5-5'))
            with self.assertRaisesRegex(bench.BenchmarkError, 'differs from requested'):
                wrong.drive(wrong.new_session('workflow'), 'go')


class OpenCodeUserAuthTests(unittest.TestCase):
    def home(self, tmp, config, data_name='opencode'):
        data, conf = Path(tmp) / 'share' / data_name, Path(tmp) / 'conf'
        data.mkdir(parents=True)
        conf.mkdir()
        (conf / 'opencode.jsonc').write_text(config)
        return {'returncode': 0, 'output': f'data {data}\nconfig {conf}\n'}

    def test_jsonc_comments_and_trailing_commas_keep_string_contents(self):
        with tempfile.TemporaryDirectory() as tmp:
            file = Path(tmp) / 'c.jsonc'
            file.write_text('{\n// note\n"url": "https://x.test/a", /* c */ "list": [1, 2,],\n}')
            self.assertEqual(bench.load_jsonc(file), {'url': 'https://x.test/a', 'list': [1, 2]})

    def test_locates_data_dir_and_only_the_selected_provider_definition(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = self.home(tmp, '{"provider": {"p": {"models": {}}, "other": {}}, "mcp": {"x": {}}}')
            with patch.object(bench, 'command', return_value=paths):
                data, definition = bench.user_opencode('opencode', 'p')
            self.assertEqual((data, definition), (Path(tmp) / 'share/opencode', {'models': {}}))

    def test_built_in_provider_without_definition_is_allowed_and_secrets_are_never_read(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = self.home(tmp, '{}')
            (Path(tmp) / 'share/opencode/auth.json').write_text('not json, must not be parsed')
            with patch.object(bench, 'command', return_value=paths):
                self.assertEqual(bench.user_opencode('opencode', 'openai')[1], None)

    def test_env_sourced_keys_and_unexpected_data_dirs_are_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = self.home(tmp, '{"provider": {"env": {"options": {"apiKey": "{env:KEY}"}}}}')
            with patch.object(bench, 'command', return_value=paths):
                with self.assertRaisesRegex(bench.BenchmarkError, 'not inherited'):
                    bench.user_opencode('opencode', 'env')
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(bench, 'command', return_value=self.home(tmp, '{}', data_name='elsewhere')):
                with self.assertRaisesRegex(bench.BenchmarkError, 'unexpected OpenCode data'):
                    bench.user_opencode('opencode', 'p')

    def test_environment_points_only_the_data_home_at_the_users_opencode(self):
        with tempfile.TemporaryDirectory() as tmp:
            env = bench.isolated_env(Path(tmp), {'PATH': '/bin'}, data_home=Path('/users/share'))
            self.assertEqual(env['XDG_DATA_HOME'], '/users/share')
            self.assertEqual(env['XDG_CONFIG_HOME'], str(Path(tmp) / 'config'))
            self.assertEqual(env['HOME'], str(Path(tmp) / 'home'))

    def test_preflight_allows_shared_data_dir_but_never_other_escapes(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = bench.prepare(Path(tmp), ROOT, 'p/m')
            shared = Path(tmp) / 'share/opencode'
            shared.mkdir(parents=True)
            api = SimpleNamespace(call=lambda *args: [])
            server = SimpleNamespace(api=api, binary='unused', info={'version': '2.2.5'})

            def paths(escaped):
                rows = {k: run / k for k in ('home','data','cache','config','state','tmp','db','log','bin','repos')}
                rows.update({k: shared / k for k in ('data', 'db', 'log', 'repos')})
                if escaped:
                    rows[escaped] = Path(tmp) / 'outside'
                return {'returncode': 0, 'output': '\n'.join(f'{k} {v}' for k, v in rows.items())}
            with patch.object(bench, 'command', return_value=paths('config')):
                with self.assertRaisesRegex(bench.BenchmarkError, 'escaped isolated run: config'):
                    bench.preflight(server, run, {}, shared)
            with patch.object(bench, 'command', return_value=paths(None)):
                with self.assertRaisesRegex(bench.BenchmarkError, 'configuration not observed'):
                    bench.preflight(server, run, {}, shared)          # paths pass; fake config is empty
                with self.assertRaisesRegex(bench.BenchmarkError, 'escaped isolated run: data'):
                    bench.preflight(server, run, {}, None)

    def test_provider_definition_is_written_into_the_private_profile(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = bench.prepare(Path(tmp), ROOT, 'p/m', 'opencode', {'p': {'models': {}}})
            config = json.loads((run / 'config/opencode/opencode.json').read_text())
            self.assertEqual(config['provider'], {'p': {'models': {}}})
            self.assertEqual([p for p in config['policies'] if p['action'] == 'provider.use' and p['effect'] == 'allow'],
                             [{'action': 'provider.use', 'resource': 'p', 'effect': 'allow'}])


@unittest.skipUnless(os.environ.get('BENCHMARK_LIVE') == '1', 'set BENCHMARK_LIVE=1 for cheap real Claude Code calls')
class ClaudeLiveSmokeTests(unittest.TestCase):
    """Two one-word haiku turns on your subscription: checks real flags, init and usage telemetry."""

    def test_real_workflow_and_responder_turns(self):
        binary = __import__('shutil').which('claude')
        self.assertTrue(binary, 'claude executable not found')
        with tempfile.TemporaryDirectory() as tmp:
            args = SimpleNamespace(action='run', backend='claude', model='haiku', responder_model=None,
                                   timeout=120, max_steps=20, max_clarifications=2, max_cost_usd=0.5)
            run = bench.prepare(Path(tmp), ROOT, 'haiku', 'claude')
            workflow = bench.ClaudeWorkflow(binary, bench.claude_env(os.environ), run, args)
            for role in ('workflow', 'responder'):
                sid = workflow.new_session(role)
                self.assertTrue(workflow.drive(sid, 'Reply with the single word: ok').strip())
                self.assertEqual(workflow.init[sid]['apiKeySource'], 'none')
            self.assertEqual(len(workflow.init[next(iter(workflow.init))]['sdlc_skills']), 6)
            usage = workflow.usage('workflow')
            self.assertIsNotNone(usage['cost_usd'])
            self.assertGreater(usage['tokens']['output'], 0)


if __name__ == '__main__':
    unittest.main()
