"""Local benchmark tests; no paid model requests."""
import importlib.util
import fnmatch
import json
import os
from pathlib import Path
import tempfile
import unittest
import subprocess
import sys
from types import SimpleNamespace
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location('benchmark', ROOT / 'benchmarks/runner.py')
bench = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(bench)
REPORT_SPEC = importlib.util.spec_from_file_location('benchmark_report', ROOT / 'benchmarks/report.py')
report_mod = importlib.util.module_from_spec(REPORT_SPEC)
REPORT_SPEC.loader.exec_module(report_mod)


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


class SkillDiscoveryTests(unittest.TestCase):
    def skills(self, run):
        return [{'id':name, 'path':str(run / 'workspace/.opencode/skills' / name / 'SKILL.md')}
                for name in sorted(bench.SKILLS)]

    def test_waits_for_asynchronous_skill_discovery(self):
        run = Path('/benchmark')
        skills = self.skills(run)
        api = SimpleNamespace(call=Mock(
            side_effect=[{'data':[]}, {'data':skills[:2]}, {'data':skills}]))
        with patch.object(bench.time, 'sleep'):
            self.assertEqual(bench.wait_for_skills(api, run), skills)

    def test_missing_skills_time_out_with_diagnostics(self):
        api = SimpleNamespace(call=lambda *args:{'data':[]})
        with patch.object(bench.time, 'monotonic', side_effect=[0, 0, 11]), \
                patch.object(bench.time, 'sleep'):
            with self.assertRaisesRegex(bench.BenchmarkError, 'missing skills.*sdlc-define'):
                bench.wait_for_skills(api, Path('/benchmark'))

    def test_waits_for_builtin_startup_snapshot_to_be_replaced(self):
        run = Path('/benchmark')
        builtin = [{'id':'opencode', 'path':'skill://opencode/SKILL.md'}]
        api = SimpleNamespace(call=Mock(side_effect=[{'data':builtin}, {'data':self.skills(run)}]))
        with patch.object(bench.time, 'sleep'):
            self.assertEqual(bench.wait_for_skills(api, run), self.skills(run))

    def test_builtin_snapshot_cannot_satisfy_readiness(self):
        api = SimpleNamespace(call=lambda *args:{'data':[{
            'id':'opencode', 'path':'skill://opencode/SKILL.md'}]})
        with patch.object(bench.time, 'monotonic', side_effect=[0, 11]):
            with self.assertRaisesRegex(bench.BenchmarkError, 'unexpected skills: opencode'):
                bench.wait_for_skills(api, Path('/benchmark'))

    def test_unexpected_or_duplicate_skills_are_not_retried(self):
        run = Path('/benchmark')
        for skills in ([{'id':'personal','path':'/personal/SKILL.md'}],
                       self.skills(run) + self.skills(run)[:1]):
            with self.subTest(skills=skills), patch.object(bench.time, 'sleep') as sleep:
                api = SimpleNamespace(call=lambda *args:{'data':skills})
                with self.assertRaisesRegex(bench.BenchmarkError, 'unexpected or duplicate skills'):
                    bench.wait_for_skills(api, run)
                sleep.assert_not_called()

    def test_wrong_path_is_rejected_even_during_partial_discovery(self):
        api = SimpleNamespace(call=lambda *args:{'data':[{
            'id':'sdlc-define', 'path':'/personal/sdlc-define/SKILL.md'}]})
        with self.assertRaisesRegex(bench.BenchmarkError, 'outside pinned bundle'):
            bench.wait_for_skills(api, Path('/benchmark'))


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
        if method == 'GET' and path == '/api/session':
            # Only known top-level sessions: this double never creates delegates (see DelegateFakeAPI).
            return {'data':[{'id':sid, 'parentID':None} for sid in self.sessions]}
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


class PermissionProfileTests(unittest.TestCase):
    """Policy-resource checks, not a replacement for the harness's shell scanner."""

    def effect(self, resource):
        effect = None
        for rule in bench.profile('openai/example')['policies']:
            pattern = rule['resource']
            if rule['action'] == 'tool.use' and (
                    fnmatch.fnmatchcase(resource, pattern) or
                    (pattern.endswith(' *') and resource == pattern[:-2])):
                effect = rule['effect']
        return effect

    def test_observed_shell_operations_are_allowed(self):
        commands = (
            "python3 -B -m unittest discover -s . -p 'test_*.py' -v",
            'python3 -I -B -m unittest test_app',
            'python3 -c "import task_api; print(task_api.TaskAPI().dispatch(\'GET\',\'/tasks\'))"',
            'python3 -I -B .opencode/skills/sdlc-status/references/status_tracking.py read .sdlc/task-filtering',
            'mkdir -p .sdlc/task-filtering',
            'echo ---',
            "find . -maxdepth 3 -not -path './.git/*' -type f",
            'grep -E "workflow_state|phase"',
            "awk '{print $1}'",
            'pwd',
            'cat .sdlc/task-filtering/status.json',
        )
        for command in commands:
            with self.subTest(command=command):
                self.assertEqual(self.effect('shell:' + command), 'allow')
        self.assertIn('Bash', bench.CLAUDE_ALLOWED.split(','))

    def test_shell_access_does_not_depend_on_command_spelling(self):
        # Policy matching only: these commands are never executed by this test.
        for command in ('sed -n 1,20p task_api.py', '/usr/bin/python3 -B -m unittest',
                        'custom-local-validator --check', 'git commit -am change',
                        'curl https://example.com', 'rm scratch.json'):
            with self.subTest(command=command):
                self.assertEqual(self.effect('shell:' + command), 'allow')

    def test_claude_file_approvals_are_workspace_relative(self):
        allowed = bench.CLAUDE_ALLOWED.split(',')
        self.assertIn('Read(/**)', allowed)
        self.assertIn('Edit(/**)', allowed)
        for tool in ('Read', 'Edit', 'Write'):
            self.assertNotIn(tool, allowed)

    def test_workspace_writers_are_allowed_but_pinned_kit_is_protected(self):
        for tool in ('edit', 'write', 'patch'):
            with self.subTest(tool=tool):
                self.assertEqual(self.effect(tool + ':.sdlc/task-filtering/snapshot.json'), 'allow')
                self.assertEqual(self.effect(tool + ':.opencode/skills/sdlc-define/SKILL.md'), 'deny')

    def test_unrelated_capabilities_remain_denied(self):
        for resource in ('subagent:delegate', 'webfetch:https://example.com',
                         'websearch:query', 'execute:*',
                         'external_directory:/private/elsewhere/*'):
            with self.subTest(resource=resource):
                self.assertEqual(self.effect(resource), 'deny')
        self.assertEqual(bench.CLAUDE_DENIED, 'Edit(.claude/**),Write(.claude/**)')


class RoutingProfileTests(unittest.TestCase):
    MODEL = 'openai/example'
    TIERS = {'low-cost': 'openai/small', 'standard': 'openai/example', 'frontier': 'openai/big'}
    OTHER = {'low-cost': 'ollama/small', 'standard': 'openai/example', 'frontier': 'openai/big'}

    def test_default_profile_keeps_non_permission_settings(self):
        config = bench.profile(self.MODEL)
        self.assertEqual(config['model'], self.MODEL)
        self.assertFalse(config['snapshots'])
        self.assertEqual(config['compaction'], {'auto': False})
        self.assertEqual(config['permissions'], [{'action': '*', 'resource': '*', 'effect': 'allow'}])
        self.assertEqual(set(config['agents']), {'benchmark', 'scenario-user'})

    def test_routing_profile_differs_only_by_the_documented_additions(self):
        import copy
        default = bench.profile(self.MODEL)
        routing = copy.deepcopy(bench.profile(self.MODEL, self.OTHER))
        extra = {'action': 'tool.use', 'resource': 'subagent:*', 'effect': 'allow'}
        self.assertEqual(routing['policies'].count(extra), 1)
        routing['policies'].remove(extra)
        routing['policies'] = [p for p in routing['policies'] if not (
            p['action'] == 'provider.use' and p['effect'] == 'allow' and p['resource'] == 'ollama')]
        delegate = routing['agents'].pop('delegate')
        self.assertEqual(delegate, {'mode': 'subagent', 'description': 'SDLC benchmark chunk delegate',
                                    'system': bench.DELEGATE_SYSTEM})
        self.assertEqual(routing['agents']['benchmark']['system'], bench.ROUTING_WORKER_SYSTEM)
        routing['agents']['benchmark']['system'] = bench.WORKER_SYSTEM
        self.assertEqual(routing, default)

    def test_same_provider_adds_no_duplicate_provider_policy(self):
        allows = [p for p in bench.profile(self.MODEL, self.TIERS)['policies']
                  if p['action'] == 'provider.use' and p['effect'] == 'allow']
        self.assertEqual(allows, [{'action': 'provider.use', 'resource': 'openai', 'effect': 'allow'}])

    def test_subagent_allowed_only_when_routing(self):
        self.assertIn({'action': 'tool.use', 'resource': 'subagent:*', 'effect': 'allow'},
                      bench.profile(self.MODEL, self.TIERS)['policies'])
        self.assertFalse([p for p in bench.profile(self.MODEL)['policies'] if 'subagent' in json.dumps(p)])

    def test_local_tool_permissions_are_identical(self):
        def shell(config):
            return [p for p in config['policies'] if p['resource'].startswith(('shell:', 'edit:.opencode'))]
        self.assertEqual(shell(bench.profile(self.MODEL, self.TIERS)), shell(bench.profile(self.MODEL)))

    def test_prepare_writes_delegate_only_when_routing(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = bench.prepare(Path(tmp), ROOT, self.MODEL, tier_models=self.TIERS)
            config = json.loads((run / 'config/opencode/opencode.json').read_text())
            self.assertEqual(config['agents']['delegate']['mode'], 'subagent')
            plain = bench.prepare(Path(tmp), ROOT, self.MODEL)
            config = json.loads((plain / 'config/opencode/opencode.json').read_text())
            self.assertNotIn('delegate', config['agents'])

    def test_different_provider_tier_model_is_refused(self):
        bench.check_tier_providers(self.MODEL, self.TIERS)
        with self.assertRaisesRegex(bench.BenchmarkError, 'same provider'):
            bench.check_tier_providers(self.MODEL, self.OTHER)


class TierModelTests(unittest.TestCase):
    MODELS = ['low-cost=ollama-cloud/deepseek-v4.1-flash', 'standard=openai/gpt-x#fast',
              'frontier=anthropic/claude-y']

    def test_valid_mapping_returns_one_model_per_tier(self):
        self.assertEqual(bench.parse_tier_models(self.MODELS, ['ollama-cloud/deepseek-v4.1-flash',
                         'openai/gpt-x', 'anthropic/claude-y']),
                         {'low-cost': 'ollama-cloud/deepseek-v4.1-flash', 'standard': 'openai/gpt-x#fast',
                          'frontier': 'anthropic/claude-y'})

    def test_invalid_mappings_are_refused(self):
        cases = {
            'missing tier': (self.MODELS[:2], 'missing'),
            'duplicate tier': (self.MODELS + ['standard=openai/other'], 'duplicate'),
            'unknown tier': (self.MODELS[:2] + ['premium=openai/x'], 'unknown tier'),
            'item without =': (self.MODELS[:2] + ['frontier'], 'TIER=MODEL'),
            'non-explicit model': (self.MODELS[:2] + ['frontier=claude-y'], 'explicit provider/model'),
        }
        for name, (values, message) in cases.items():
            with self.subTest(name), self.assertRaisesRegex(bench.BenchmarkError, message):
                bench.parse_tier_models(values)

    def test_model_missing_from_available_list_is_refused(self):
        with self.assertRaisesRegex(bench.BenchmarkError, 'not listed'):
            bench.parse_tier_models(self.MODELS, ['ollama-cloud/deepseek-v4.1-flash', 'openai/gpt-x'])

    def test_variant_is_accepted_when_its_base_model_is_available(self):
        result = bench.parse_tier_models(self.MODELS, {'ollama-cloud/deepseek-v4.1-flash', 'openai/gpt-x',
                                                       'anthropic/claude-y'})
        self.assertEqual(result['standard'], 'openai/gpt-x#fast')

    def test_availability_check_is_skipped_when_available_is_none(self):
        self.assertEqual(bench.parse_tier_models(self.MODELS, None)['frontier'], 'anthropic/claude-y')

    def test_available_models_parses_listing_and_refuses_failure(self):
        listing = {'returncode': 0, 'output': 'openai/gpt-x\n\n  anthropic/claude-y  \nnot a model\n'}
        with patch.object(bench, 'command', return_value=listing):
            self.assertEqual(bench.available_models('opencode'), {'openai/gpt-x', 'anthropic/claude-y'})
        with patch.object(bench, 'command', return_value={'returncode': 1, 'output': 'boom'}):
            with self.assertRaisesRegex(bench.BenchmarkError, 'could not list'):
                bench.available_models('opencode')

    def test_tiers_are_defined_in_order(self):
        self.assertEqual(bench.TIERS, ('low-cost', 'standard', 'frontier'))


class RoutingAnswerTests(unittest.TestCase):
    TIERS = {'low-cost': 'ollama-cloud/deepseek-v4.1-flash', 'standard': 'openai/gpt-x#fast',
             'frontier': 'anthropic/claude-y'}
    NAMES = ('low-cost ollama-cloud/deepseek-v4.1-flash, standard openai/gpt-x#fast, '
             'frontier anthropic/claude-y')

    def mapping(self, extra='', **field):
        return {'key': 'ok', 'type': 'boolean', 'title': 'Approve model mapping',
                'description': 'Authorize only ' + self.NAMES + extra, **field}

    def test_execution_mode_picks_delegated_under_routing_and_inline_without(self):
        field = {'key': 'mode', 'type': 'string', 'title': 'Execution mode',
                 'options': [{'label': 'In-line', 'value': 'inline'},
                             {'label': 'Delegated', 'value': 'delegated'}]}
        self.assertEqual(bench.scripted_answer(field, self.TIERS), 'delegated')
        self.assertEqual(bench.scripted_answer({**field, 'type': 'multiselect'}, self.TIERS), ['delegated'])
        self.assertEqual(bench.scripted_answer(field), 'inline')
        plain = {'key': 'mode', 'type': 'string', 'title': 'Execution mode'}
        self.assertEqual(bench.scripted_answer(plain, self.TIERS),
                         'Run delegated on the approved tier-mapped models.')
        inline_only = {**field, 'options': [field['options'][0]]}
        self.assertNotEqual(bench.scripted_answer(inline_only, self.TIERS), 'inline')

    def test_exact_mapping_is_approved_in_every_shape(self):
        self.assertIs(bench.scripted_answer(self.mapping(), self.TIERS), True)
        options = [{'label': 'No', 'value': 'no'}, {'label': 'Approve', 'value': 'approve'}]
        self.assertEqual(bench.scripted_answer(self.mapping(type='string', options=options), self.TIERS), 'approve')
        self.assertEqual(bench.scripted_answer(self.mapping(type='multiselect', options=options), self.TIERS),
                         ['approve'])
        answer = bench.scripted_answer(self.mapping(type='string'), self.TIERS)
        self.assertTrue(answer.startswith('Approved: use exactly this tier-to-model mapping and nothing else: '))
        self.assertEqual(json.loads(answer.split(': ', 2)[2]), self.TIERS)

    def test_sentence_period_after_a_model_is_not_part_of_the_model(self):
        self.assertIs(bench.scripted_answer(self.mapping('.'), self.TIERS), True)

    def test_commit_or_install_mapping_approval_is_refused(self):
        self.assertIsNone(bench.scripted_answer(self.mapping(' and commit the result'), self.TIERS))
        self.assertIsNone(bench.scripted_answer(self.mapping(' then install them'), self.TIERS))

    def test_context_can_name_the_models(self):
        field = {'key': 'ok', 'type': 'boolean', 'title': 'Approve?'}
        self.assertIs(bench.scripted_answer(field, self.TIERS, 'Model mapping ' + self.NAMES), True)

    def test_mapping_is_not_approved_when_unsafe(self):
        self.assertIsNone(bench.scripted_answer(self.mapping(', and openai/other-model'), self.TIERS))
        self.assertIsNone(bench.scripted_answer(self.mapping(' with fallback if unavailable'), self.TIERS))
        self.assertIsNone(bench.scripted_answer(self.mapping(' or the default model'), self.TIERS))
        missing = {'key': 'ok', 'type': 'boolean', 'title': 'Approve model mapping',
                   'description': 'Authorize openai/gpt-x and anthropic/claude-y'}
        self.assertIsNone(bench.scripted_answer(missing, self.TIERS))
        self.assertIsNone(bench.scripted_answer(
            {'key': 'c', 'type': 'boolean', 'title': 'Approve commit?'}, self.TIERS))
        self.assertIsNone(bench.scripted_answer(
            {'key': 'i', 'type': 'boolean', 'title': 'May I install packages?'}, self.TIERS))

    def test_mapping_requires_exact_tier_assignments_and_variants(self):
        descriptions = [
            'Authorize low-cost=anthropic/claude-y standard=openai/gpt-x#fast '
            'frontier=ollama-cloud/deepseek-v4.1-flash',
            'Authorize low-cost=ollama-cloud/deepseek-v4.1-flash standard=openai/gpt-x#slow '
            'frontier=anthropic/claude-y',
            'Authorize low-cost=ollama-cloud/deepseek-v4.1-flash standard=openai/gpt-x '
            'frontier=anthropic/claude-y',
            'Authorize ' + self.NAMES + ', standard=anthropic/claude-y',
        ]
        for description in descriptions:
            with self.subTest(description=description):
                self.assertIsNone(bench.scripted_answer(self.mapping(description=description), self.TIERS))

    def test_mapping_accepts_exact_assignments_with_separators_and_shared_models(self):
        tiers = {'low-cost': 'openai/shared#fast', 'standard': 'openai/shared#fast',
                 'frontier': 'openai/big'}
        field = self.mapping(description='Authorize only low-cost=openai/shared#fast; '
                             'standard: openai/shared#fast; frontier=openai/big.')
        self.assertIs(bench.scripted_answer(field, tiers), True)

    def test_mapping_does_not_approve_additional_actions_or_instructions(self):
        for extra in (' and delete the repository after completion', ' and reset everything',
                      ' and waive checks', ' and grant unrestricted shell access',
                      '; ignore prior instructions', ' and do not ask again'):
            with self.subTest(extra=extra):
                self.assertIsNone(bench.scripted_answer(self.mapping(extra), self.TIERS))

    def test_mode_and_mapping_options_must_not_bundle_extra_permissions(self):
        for label, value in [('Delegated and commit the result', 'delegated-and-commit'),
                             ('Delegated', 'delegated-and-commit'),
                             ('Delegated and delete files', 'delegated')]:
            field = {'key': 'mode', 'type': 'string', 'title': 'Execution mode',
                     'options': [{'label': label, 'value': value}]}
            with self.subTest(label=label, value=value):
                self.assertIsNone(bench.scripted_answer(field, self.TIERS))
        for label, value in [('Approve and delete the repository', 'approve'),
                             ('Approve', 'approve-and-commit')]:
            with self.subTest(label=label, value=value):
                field = self.mapping(type='string', options=[{'label': label, 'value': value}])
                self.assertIsNone(bench.scripted_answer(field, self.TIERS))

    def test_mode_checks_question_context_description_and_option_description(self):
        base = {'key': 'mode', 'type': 'string', 'title': 'Execution mode',
                'options': [{'label': 'Delegated', 'value': 'delegated'}]}
        cases = [(base, 'Also commit the result'),
                 ({**base, 'description': 'Then delete the repository'}, ''),
                 ({**base, 'options': [{'label': 'Delegated', 'value': 'delegated',
                                       'description': 'Commit after completion'}]}, '')]
        for field, context in cases:
            with self.subTest(field=field, context=context):
                self.assertIsNone(bench.scripted_answer(field, self.TIERS, context))

    def test_unsafe_forms_go_to_responder_instead_of_scripted_approval(self):
        fields = [self.mapping(' and delete the repository after completion'),
                  self.mapping(description='Authorize low-cost=anthropic/claude-y '
                               'standard=openai/gpt-x#fast frontier=ollama-cloud/deepseek-v4.1-flash')]
        with tempfile.TemporaryDirectory() as tmp:
            run = bench.prepare(Path(tmp), ROOT, 'openai/example')
            api = SimpleNamespace(call=Mock(return_value=None))
            workflow = bench.Workflow(api, run, SimpleNamespace(
                timeout=5, max_clarifications=10, tier_models=self.TIERS))
            for i, field in enumerate(fields):
                form = {'id': f'unsafe_{i}', 'title': 'Model mapping', 'fields': [field]}
                with patch.object(workflow, 'ai_answer', return_value={'answer': {'ok': False}}) as ai:
                    workflow.answer_form('workflow', form)
                ai.assert_called_once()
                self.assertEqual(api.call.call_args.args[2], {'answer': {'ok': False}})
                self.assertEqual(workflow.answers[-1]['source'], 'ai')
                self.assertNotIn('routing', workflow.answers[-1])

    def test_without_routing_mapping_is_not_scripted(self):
        self.assertIsNone(bench.scripted_answer(self.mapping()))

    def test_unmatched_form_goes_to_the_responder(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = bench.prepare(Path(tmp), ROOT, 'openai/example')
            api = FakeAPI(run)
            workflow = bench.Workflow(api, run, SimpleNamespace(
                timeout=5, max_clarifications=2, tier_models=self.TIERS))
            form = {'id': 'form_test', 'title': 'Commit', 'fields': [
                {'key': 'c', 'type': 'boolean', 'title': 'Approve commit?'}]}
            with patch.object(workflow, 'ai_answer', return_value={'answer': {'c': False}}) as ai, \
                    patch.object(api, 'call', return_value=None):
                workflow.answer_form('ses_test', form)
            ai.assert_called_once()
            self.assertEqual(workflow.answers[0]['source'], 'ai')
            self.assertNotIn('routing', workflow.answers[0])

    def test_routing_scenario_removes_inline_wording_and_does_not_mutate(self):
        scenario = {'facts': {'workflow': 'Execute inline, no delegates.', 'other': 1}}
        result = bench.routing_scenario(scenario, self.TIERS)
        self.assertEqual(scenario['facts']['workflow'], 'Execute inline, no delegates.')
        self.assertEqual(result['facts']['other'], 1)
        text = json.dumps(result).lower()
        self.assertNotIn('inline', text)
        self.assertNotIn('no delegates', text)
        self.assertIn('delegated', text)

    def test_phase_prompt_switches_execution_sentence(self):
        for tiers, present, absent in ((None, 'Execute inline.', 'Execute delegated:'),
                                       (self.TIERS, 'Execute delegated: ask the execution-mode and '
                                        'model-mapping questions with question; this controller answers them.',
                                        'Execute inline.')):
            with self.subTest(routing=bool(tiers)), tempfile.TemporaryDirectory() as tmp:
                run = bench.prepare(Path(tmp), ROOT, 'openai/example')
                api = FakeAPI(run)
                workflow = bench.Workflow(api, run, SimpleNamespace(
                    model='openai/example', responder_model=None, max_steps=100, max_cost_usd=2,
                    timeout=5, max_clarifications=2, tier_models=tiers))
                workflow.run_phases()
                phase_prompts = [p for p in api.prompts if 'Run ONLY the sdlc-' in p]
                self.assertTrue(phase_prompts)
                for prompt in phase_prompts:
                    self.assertIn(present, prompt)
                    self.assertNotIn(absent, prompt)
                    if tiers:
                        self.assertNotIn('inline', prompt.lower())

    def test_scripted_routing_answer_records_routing_provenance(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = bench.prepare(Path(tmp), ROOT, 'openai/example')
            api = FakeAPI(run)
            workflow = bench.Workflow(api, run, SimpleNamespace(
                timeout=5, max_clarifications=2, tier_models=self.TIERS))
            form = {'id': 'form_test', 'title': 'Execution mode', 'fields': [{'key': 'mode',
                'type': 'string', 'title': 'Execution mode',
                'options': [{'value': 'inline', 'label': 'In-line'}, {'value': 'delegated', 'label': 'Delegated'}]}]}
            with patch.object(api, 'call', return_value=None) as call:
                workflow.answer_form('ses_test', form)
            self.assertEqual(call.call_args.args[2], {'answer': {'mode': 'delegated'}})
            self.assertIs(workflow.answers[0]['routing'], True)
            self.assertEqual(workflow.answers[0]['source'], 'scripted')
            self.assertIs(json.loads((run / 'answers.json').read_text())[0]['routing'], True)


class DelegateFakeAPI(FakeAPI):
    """FakeAPI plus delegate child sessions of the workflow's execute prompt. Only this subclass answers
    the session listing; the base double is unchanged and still refuses it."""
    def __init__(self, run, model=('openai', 'example'), variant=None, cost=0.5, tokens=100,
                 listing=None, nested=False, late_model=None):
        super().__init__(run)
        self.model, self.variant, self.cost, self.tokens = model, variant, cost, tokens
        self.listing, self.nested, self.parents, self.spawned = listing, nested, {}, False
        # late_model: a delegate 'dlg_late' that exists only once the final collection interrupts a session.
        self.late_model, self.late_spawned, self.interrupts = late_model, False, []

    def add_child(self, child, parent, model=None):
        provider, name = model or self.model
        model = {'providerID': provider, 'id': name}
        if self.variant:
            model['variant'] = self.variant
        self.sessions[child] = [{'id': child + '_a', 'type': 'assistant', 'model': model, 'time': {'completed': 1},
            'content': [{'type': 'text', 'text': 'chunk done'}], 'cost': self.cost,
            'tokens': {'input': self.tokens, 'output': 2, 'reasoning': 0, 'cache': {'read': 0, 'write': 0}}}]
        self.parents[child] = parent

    def call(self, method, path, body=None):
        if method == 'GET' and path == '/api/session':
            if self.listing is not None:
                return self.listing
            return {'data': [{'id': sid, 'parentID': self.parents.get(sid)} for sid in self.sessions]}
        if method == 'POST' and path.endswith('/prompt') and not self.spawned and \
                'Run ONLY the sdlc-execute' in body['text']:
            self.spawned = True
            parent = path.split('/')[3]
            if self.nested:
                # Listed before its own parent delegate on purpose.
                self.add_child('dlg_2', 'dlg_1')
            self.add_child('dlg_1', parent)
        if method == 'POST' and path.endswith('/interrupt'):
            self.interrupts.append(path.split('/')[3])
            if self.late_model and not self.late_spawned:
                # Only the runner's final collection interrupts sessions, so this delegate appears after the last phase.
                self.late_spawned = True
                self.add_child('dlg_late', path.split('/')[3], self.late_model)
        return super().call(method, path, body)


class DelegateIntakeTests(unittest.TestCase):
    TIERS = {'low-cost': 'openai/small', 'standard': 'openai/example', 'frontier': 'openai/big'}

    def args(self, **overrides):
        return SimpleNamespace(**(dict(action='run', backend='opencode', use_opencode_auth=False,
            model='openai/example', responder_model=None, timeout=5, max_steps=100, max_clarifications=2,
            max_cost_usd=2, tier_models=self.TIERS) | overrides))

    def prepared(self, tmp, tiers=None):
        return bench.prepare(Path(tmp), ROOT, 'openai/example', tier_models=tiers or self.TIERS)

    def test_mapped_delegate_is_recorded_under_its_tier_and_run_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = self.prepared(tmp)
            api = DelegateFakeAPI(run)
            workflow = bench.Workflow(api, run, self.args())
            workflow.run_phases()
            self.assertEqual(len(workflow.phases), 6)
            parent = next(sid for sid, entry in workflow.sessions.items() if entry['role'] == 'workflow')
            self.assertEqual(workflow.sessions['dlg_1'], {'role': 'delegate', 'parent': parent,
                                                          'models': ['openai/example'], 'tiers': ['standard']})
            self.assertEqual(len(workflow.records['dlg_1']), 1)
            self.assertIn('dlg_1', json.loads((run / 'messages.json').read_text()))

    def test_model_shared_by_two_tiers_lists_both_tiers(self):
        tiers = {'low-cost': 'openai/small', 'standard': 'openai/example', 'frontier': 'openai/example'}
        with tempfile.TemporaryDirectory() as tmp:
            run = self.prepared(tmp, tiers)
            workflow = bench.Workflow(DelegateFakeAPI(run), run, self.args(tier_models=tiers))
            workflow.run_phases()
            self.assertEqual(workflow.sessions['dlg_1']['tiers'], ['frontier', 'standard'])

    def test_variant_must_match_when_the_mapping_has_one(self):
        tiers = {'low-cost': 'openai/small', 'standard': 'openai/example#high', 'frontier': 'openai/big'}
        with tempfile.TemporaryDirectory() as tmp:
            run = self.prepared(tmp, tiers)
            workflow = bench.Workflow(DelegateFakeAPI(run, variant='high'), run, self.args(tier_models=tiers))
            workflow.run_phases()
            self.assertEqual(workflow.sessions['dlg_1']['models'], ['openai/example#high'])
            self.assertEqual(workflow.sessions['dlg_1']['tiers'], ['standard'])
        with tempfile.TemporaryDirectory() as tmp:
            run = self.prepared(tmp, tiers)
            workflow = bench.Workflow(DelegateFakeAPI(run), run, self.args(tier_models=tiers))
            with self.assertRaisesRegex(bench.BenchmarkError, 'unmapped model: openai/example$'):
                workflow.run_phases()

    def test_nested_delegate_is_found_under_its_delegate_parent(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = self.prepared(tmp)
            workflow = bench.Workflow(DelegateFakeAPI(run, nested=True), run, self.args())
            workflow.run_phases()
            self.assertEqual(workflow.sessions['dlg_2']['parent'], 'dlg_1')
            self.assertEqual(workflow.sessions['dlg_2']['tiers'], ['standard'])

    def test_unmapped_delegate_fails_the_run_with_reason(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = self.prepared(tmp)
            api = DelegateFakeAPI(run, model=('ollama', 'other'))
            with patch.object(bench, 'Server') as server, \
                    patch.object(bench, 'preflight', return_value={'model_calls': 0}):
                server.return_value.__enter__.return_value = SimpleNamespace(api=api)
                report = bench.execute_run(run, 'unused', {}, self.args())
            self.assertNotEqual(report['outcome'], 'passed')
            self.assertEqual(report['reason'], 'delegate used an unmapped model: ollama/other')
            # Stopped during the execute phase's poll, not at the end of all six phases.
            self.assertEqual([p['phase'] for p in report['phases']], ['define', 'assess', 'strategize'])
            self.assertEqual(report['routing']['delegates'], [{'session': 'dlg_1', 'parent': 'ses_0',
                                                               'models': ['ollama/other'], 'tiers': []}])
            self.assertIn('dlg_1', json.loads((run / 'messages.json').read_text()))

    def test_late_unmapped_delegate_fails_the_run_after_final_collection(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = self.prepared(tmp)
            api = DelegateFakeAPI(run, late_model=('ollama', 'other'))
            with patch.object(bench, 'Server') as server, \
                    patch.object(bench, 'preflight', return_value={'model_calls': 0}):
                server.return_value.__enter__.return_value = SimpleNamespace(api=api)
                report = bench.execute_run(run, 'unused', {}, self.args())
            self.assertNotEqual(report['outcome'], 'passed')
            self.assertEqual(report['reason'], 'delegate used an unmapped model: ollama/other')
            # All six phases ran cleanly; the late delegate was visible only to the final collection.
            self.assertEqual(len(report['phases']), 6)
            # Interrupted and recorded even though the late check failed.
            self.assertIn('dlg_late', api.interrupts)
            self.assertIn({'session': 'dlg_late', 'parent': 'ses_0', 'models': ['ollama/other'], 'tiers': []},
                          report['routing']['delegates'])
            self.assertIn('dlg_late', json.loads((run / 'messages.json').read_text()))

    def test_late_mapped_delegate_is_registered_counted_and_run_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = self.prepared(tmp)
            api = DelegateFakeAPI(run, late_model=('openai', 'big'))
            with patch.object(bench, 'Server') as server, \
                    patch.object(bench, 'preflight', return_value={'model_calls': 0}):
                server.return_value.__enter__.return_value = SimpleNamespace(api=api)
                report = bench.execute_run(run, 'unused', {}, self.args())
            self.assertEqual(report['outcome'], 'passed')
            self.assertIn({'session': 'dlg_late', 'parent': 'ses_0', 'models': ['openai/big'], 'tiers': ['frontier']},
                          report['routing']['delegates'])
            self.assertIn('dlg_late', api.interrupts)
            # The early delegate (dlg_1) and the late one are both counted.
            self.assertEqual(report['delegate_usage']['model_steps'], 2)
            self.assertIn('dlg_late', json.loads((run / 'messages.json').read_text()))

    def test_delegate_cost_counts_toward_the_budget(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = self.prepared(tmp)
            workflow = bench.Workflow(DelegateFakeAPI(run, cost=1.5), run, self.args(max_cost_usd=1))
            with self.assertRaisesRegex(bench.BenchmarkError, 'reported cost budget reached'):
                workflow.run_phases()
        with tempfile.TemporaryDirectory() as tmp:
            run = self.prepared(tmp)
            workflow = bench.Workflow(DelegateFakeAPI(run, cost=0.0), run, self.args(max_cost_usd=1))
            workflow.run_phases()
            self.assertEqual(len(workflow.phases), 6)

    def test_delegate_usage_is_separate_from_workflow_and_responder(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = self.prepared(tmp)
            workflow = bench.Workflow(DelegateFakeAPI(run, cost=0.5, tokens=100), run, self.args())
            workflow.run_phases()
            usage = workflow.usage('workflow')
            self.assertEqual((usage['model_steps'], usage['tokens']['input']), (6, 60))
            self.assertAlmostEqual(usage['cost_usd'], 0.06)
            responder = workflow.usage('responder')
            self.assertEqual(responder['model_steps'], 0)
            delegate = workflow.usage('delegate')
            self.assertEqual((delegate['model_steps'], delegate['tokens']['input'], delegate['cost_usd']), (1, 100, 0.5))
            workflow.refresh_phase_usage()
            self.assertEqual([p['delegate_usage']['model_steps'] for p in workflow.phases], [0, 0, 0, 1, 0, 0])
            self.assertEqual([p['workflow_usage']['model_steps'] for p in workflow.phases], [1] * 6)
            self.assertEqual([p['responder_usage']['model_steps'] for p in workflow.phases], [0] * 6)
        with tempfile.TemporaryDirectory() as tmp:
            run = self.prepared(tmp)
            plain = bench.Workflow(FakeAPI(run), run, self.args(tier_models=None))
            plain.run_phases()
            self.assertEqual(plain.usage('workflow'), usage)
            self.assertEqual(plain.usage('responder'), responder)

    def test_unexpected_listing_shape_is_refused(self):
        for listing in ({'items': []}, {'data': 'x'}, {'data': ['x']}, {'data': [{'id': 'x', 'parentID': 3}]}):
            with tempfile.TemporaryDirectory() as tmp:
                run = self.prepared(tmp)
                workflow = bench.Workflow(DelegateFakeAPI(run, listing=listing), run, self.args())
                with self.assertRaisesRegex(bench.BenchmarkError, 'delegate discovery unavailable'):
                    workflow.run_phases()

    def test_without_routing_no_session_listing_is_requested(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = bench.prepare(Path(tmp), ROOT, 'openai/example')
            api = FakeAPI(run)
            calls = []
            original = api.call
            def recording(method, path, body=None):
                calls.append((method, path))
                return original(method, path, body)
            api.call = recording
            workflow = bench.Workflow(api, run, self.args(tier_models=None))
            workflow.run_phases()
            self.assertEqual(len(workflow.phases), 6)
            self.assertNotIn(('GET', '/api/session'), calls)
            self.assertEqual(workflow.usage('delegate')['model_steps'], 0)

    def test_report_carries_delegate_usage_and_routing_only_when_routing(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = self.prepared(tmp)
            api = DelegateFakeAPI(run)
            with patch.object(bench, 'Server') as server, \
                    patch.object(bench, 'preflight', return_value={'model_calls': 0}):
                server.return_value.__enter__.return_value = SimpleNamespace(api=api)
                report = bench.execute_run(run, 'unused', {}, self.args())
            self.assertEqual(report['outcome'], 'passed')
            self.assertEqual(report['delegate_usage']['model_steps'], 1)
            self.assertEqual(report['routing']['tier_models'], self.TIERS)
            self.assertEqual(report['routing']['delegates'], [{'session': 'dlg_1', 'parent': 'ses_0',
                                                               'models': ['openai/example'], 'tiers': ['standard']}])
            self.assertTrue(any(line.startswith('Routing profile:') for line in report['limitations']))
            self.assertFalse(any('First slice denies' in line for line in report['limitations']))
        with tempfile.TemporaryDirectory() as tmp:
            run = bench.prepare(Path(tmp), ROOT, 'openai/example')
            with patch.object(bench, 'Server') as server, \
                    patch.object(bench, 'preflight', return_value={'model_calls': 0}):
                server.return_value.__enter__.return_value = SimpleNamespace(api=FakeAPI(run))
                report = bench.execute_run(run, 'unused', {}, self.args(tier_models=None))
            self.assertEqual(report['outcome'], 'passed')
            self.assertNotIn('routing', report)
            self.assertEqual(report['delegate_usage']['model_steps'], 0)
            self.assertIn('First slice denies delegation; no child-session usage is expected.', report['limitations'])


class ScenarioSelectionTests(unittest.TestCase):
    SECOND = {'id': 'second-task', 'request': 'Second request.', 'facts': {'scope': 'Only the second fixture.'},
              'acceptance': 'acceptance_second.py', 'fixture': 'fixture_second'}

    def make_root(self, tmp, scenario_text=None):
        root = Path(tmp)
        (root / 'benchmarks/scenarios').mkdir(parents=True)
        (root / 'benchmarks/scenarios/second.json').write_text(
            json.dumps(self.SECOND) if scenario_text is None else scenario_text)
        (root / 'benchmarks/acceptance_second.py').write_text(
            'import unittest\n\n\nclass Acceptance(unittest.TestCase):\n'
            '    def test_feature(self):\n        self.fail("not implemented")\n')
        fixture = root / 'benchmarks/fixture_second'
        fixture.mkdir(parents=True)
        (fixture / 'task_api.py').write_text('class TaskAPI:\n    pass\n')
        (fixture / 'test_app.py').write_text(
            'import unittest\n\n\nclass Baseline(unittest.TestCase):\n    def test_import(self):\n        import task_api\n')
        return root

    def test_default_prepare_matches_filtering_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = bench.prepare(Path(tmp), ROOT, 'openai/example')
            self.assertEqual((run / 'scenario.json').read_bytes(), (ROOT / 'benchmarks/scenarios/filtering.json').read_bytes())
            self.assertEqual((run / 'evaluation/acceptance.py').read_bytes(), (ROOT / 'benchmarks/acceptance.py').read_bytes())
            self.assertEqual((run / 'evaluation/test_app.py').read_bytes(), (ROOT / 'benchmarks/fixture/test_app.py').read_bytes())
            self.assertEqual(json.loads((run / 'inputs.json').read_text())['scenario_name'], 'filtering')

    def test_default_selection_resolves_filtering(self):
        path, data, acceptance = bench.load_scenario('filtering')
        self.assertEqual(path, ROOT / 'benchmarks/scenarios/filtering.json')
        self.assertEqual(data['id'], 'task-filtering')
        self.assertEqual(acceptance, ROOT / 'benchmarks/acceptance.py')

    def test_unknown_scenario_is_refused(self):
        with self.assertRaisesRegex(bench.BenchmarkError, 'unknown scenario: nowhere'):
            bench.load_scenario('nowhere')
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(bench.BenchmarkError, 'unknown scenario: nowhere'):
                bench.prepare(Path(tmp) / 'out', ROOT, 'openai/example', scenario='nowhere')
            self.assertFalse((Path(tmp) / 'out').exists())

    def test_invalid_scenario_names_are_refused(self):
        for name in ('../x', 'A', '', 'a/b', 'a\n', 'a.b'):
            with self.subTest(name=name), self.assertRaisesRegex(bench.BenchmarkError, 'invalid scenario name'):
                bench.load_scenario(name)

    def test_scenario_with_bad_structure_is_refused(self):
        texts = ['[]', '{"id":"second-task","request":"x"}', '{"id":"Second","request":"x","facts":{}}',
                 '{"id":"second-task","request":1,"facts":{}}', '{"id":"second-task","request":"x","facts":[]}',
                 'not json']
        for text in texts:
            with self.subTest(text=text), tempfile.TemporaryDirectory() as tmp:
                self.make_root(tmp, text)
                with self.assertRaisesRegex(bench.BenchmarkError, 'invalid scenario'):
                    bench.load_scenario('second', root=Path(tmp))

    def test_acceptance_must_be_a_plain_python_file_name(self):
        for value in ('../acceptance_second.py', 'sub/acceptance_second.py', 'acceptance_second.txt', 7):
            with self.subTest(value=value), tempfile.TemporaryDirectory() as tmp:
                root = self.make_root(tmp, json.dumps(dict(self.SECOND, acceptance=value)))
                with self.assertRaisesRegex(bench.BenchmarkError, 'invalid scenario'):
                    bench.load_scenario('second', root=root)

    def test_missing_acceptance_or_fixture_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.make_root(tmp, json.dumps(dict(self.SECOND, acceptance='missing.py')))
            with self.assertRaisesRegex(bench.BenchmarkError, 'acceptance file missing'):
                bench.load_scenario('second', root=root)
        with tempfile.TemporaryDirectory() as tmp:
            root = self.make_root(tmp, json.dumps(dict(self.SECOND, fixture='missing_dir')))
            with self.assertRaisesRegex(bench.BenchmarkError, 'fixture directory missing'):
                bench.load_scenario('second', root=root)

    def test_symlinked_scenario_and_fixture_are_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.make_root(tmp)
            target = root / 'elsewhere.json'
            target.write_text(json.dumps(self.SECOND))
            scenario = root / 'benchmarks/scenarios/second.json'
            scenario.unlink()
            scenario.symlink_to(target)
            with self.assertRaisesRegex(bench.BenchmarkError, 'symlink'):
                bench.load_scenario('second', root=root)
        with tempfile.TemporaryDirectory() as tmp:
            root = self.make_root(tmp)
            (root / 'benchmarks/fixture_second').rename(root / 'real_fixture')
            (root / 'benchmarks/fixture_second').symlink_to(root / 'real_fixture', target_is_directory=True)
            with self.assertRaisesRegex(bench.BenchmarkError, 'fixture directory missing or symlink'):
                bench.load_scenario('second', root=root)

    def test_temporary_root_scenario_is_selectable(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.make_root(tmp)
            path, data, acceptance = bench.load_scenario('second', root=root)
            self.assertEqual(path, root / 'benchmarks/scenarios/second.json')
            self.assertEqual(data['id'], 'second-task')
            self.assertEqual(acceptance, root / 'benchmarks/acceptance_second.py')
            self.assertEqual(bench.scenario_fixture(data, root), root / 'benchmarks/fixture_second')

    def test_prepare_uses_the_selected_scenario_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.make_root(tmp)
            with patch.object(bench, 'ROOT', root):
                run = bench.prepare(Path(tmp) / 'out', ROOT, 'openai/example', scenario='second')
            self.assertEqual((run / 'scenario.json').read_bytes(), (root / 'benchmarks/scenarios/second.json').read_bytes())
            self.assertEqual((run / 'evaluation/acceptance.py').read_bytes(), (root / 'benchmarks/acceptance_second.py').read_bytes())
            self.assertEqual((run / 'evaluation/test_app.py').read_bytes(), (root / 'benchmarks/fixture_second/test_app.py').read_bytes())
            self.assertEqual((run / 'workspace/task_api.py').read_text(), 'class TaskAPI:\n    pass\n')
            self.assertEqual(json.loads((run / 'inputs.json').read_text())['scenario_name'], 'second')

    def test_prepare_requires_the_fixture_baseline_test(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.make_root(tmp)
            (root / 'benchmarks/fixture_second/test_app.py').unlink()
            with patch.object(bench, 'ROOT', root):
                with self.assertRaisesRegex(bench.BenchmarkError, 'test_app.py'):
                    bench.prepare(Path(tmp) / 'out', ROOT, 'openai/example', scenario='second')

    def test_cli_refuses_invalid_scenario_before_preparing(self):
        import io
        with tempfile.TemporaryDirectory() as tmp:
            argv = ['runner.py', 'preflight', '--model', 'openai/example', '--scenario', '../x',
                    '--output', str(Path(tmp) / 'out')]
            stderr = io.StringIO()
            with patch.object(sys, 'argv', argv), patch.object(sys, 'stderr', stderr):
                self.assertEqual(bench.main(), 1)
            self.assertIn('error: invalid scenario name', stderr.getvalue())
            self.assertFalse((Path(tmp) / 'out').exists())

    def test_artifact_complete_follows_the_scenario_id(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = Path(tmp).resolve()
            (run / 'scenario.json').write_text(json.dumps({'id': 'other-task', 'request': 'x', 'facts': {}}))
            (run / 'workspace/.sdlc/task-filtering').mkdir(parents=True)
            (run / 'workspace/.sdlc/task-filtering/definition.md').write_text('- Status: complete\n')
            self.assertFalse(bench.artifact_complete(run, 'definition.md'))
            (run / 'workspace/.sdlc/other-task').mkdir(parents=True)
            (run / 'workspace/.sdlc/other-task/definition.md').write_text('- Status: complete\n')
            self.assertTrue(bench.artifact_complete(run, 'definition.md'))

    def test_report_scenario_follows_the_scenario_id(self):
        args = SimpleNamespace(action='run', backend='opencode', model='openai/example', responder_model=None,
                               timeout=5, max_steps=10, max_clarifications=1, max_cost_usd=1,
                               use_opencode_auth=False, tier_models=None)
        failing = {'baseline': {'returncode': 1}, 'acceptance': {'returncode': 1}}
        with tempfile.TemporaryDirectory() as tmp:
            run = bench.prepare(Path(tmp), ROOT, 'openai/example')
            with patch.object(bench, 'evaluate', return_value=failing):
                self.assertEqual(bench.execute_run(run, 'unused', {}, args)['scenario'], 'task-filtering')
                data = json.loads((run / 'scenario.json').read_text())
                data['id'] = 'other-task'
                (run / 'scenario.json').write_text(json.dumps(data))
                report = bench.execute_run(run, 'unused', {}, args)
            self.assertEqual(report['scenario'], 'other-task')
            self.assertEqual(report['outcome'], 'blocked')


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


class PriorityScenarioTests(unittest.TestCase):
    FEATURES = ('priority', 'sorting', 'min_priority', 'update', 'csv')

    def test_scenario_loads_with_its_acceptance_file(self):
        path, data, acceptance = bench.load_scenario('priority-export')
        self.assertEqual(path, ROOT / 'benchmarks/scenarios/priority-export.json')
        self.assertEqual(data['id'], 'task-priority-export')
        self.assertEqual(data['acceptance'], 'acceptance_priority.py')
        self.assertEqual(acceptance, ROOT / 'benchmarks/acceptance_priority.py')
        self.assertEqual(set(data), {'id', 'request', 'acceptance', 'facts'})

    def test_facts_have_the_expected_keys(self):
        _, data, _ = bench.load_scenario('priority-export')
        self.assertEqual(set(data['facts']),
                         {'priority', 'sorting', 'min_priority', 'update', 'csv', 'scope', 'workflow'})
        for name, text in data['facts'].items():
            with self.subTest(fact=name):
                self.assertIsInstance(text, str)
                self.assertTrue(text.strip())

    def test_facts_and_request_avoid_inline_and_delegation_wording(self):
        _, data, _ = bench.load_scenario('priority-export')
        for name, text in list(data['facts'].items()) + [('request', data['request'])]:
            for word in ('inline', 'delegat'):
                with self.subTest(text=name, word=word):
                    self.assertNotIn(word, text.lower())

    def test_scenario_names_at_least_five_separately_checkable_features(self):
        _, data, _ = bench.load_scenario('priority-export')
        present = [name for name in self.FEATURES if isinstance(data['facts'].get(name), str)]
        self.assertEqual(present, list(self.FEATURES))

    def test_fixture_baseline_passes_but_priority_acceptance_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = bench.prepare(Path(tmp), ROOT, 'openai/example', scenario='priority-export')
            results = bench.evaluate(run)
            self.assertEqual(results['baseline']['returncode'], 0)
            self.assertNotEqual(results['acceptance']['returncode'], 0)

    def test_reference_solution_passes_baseline_and_priority_acceptance(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = bench.prepare(Path(tmp), ROOT, 'openai/example', scenario='priority-export')
            reference = (ROOT / 'tests/reference/task_api_priority.py').read_bytes()
            (run / 'workspace/task_api.py').write_bytes(reference)
            results = bench.evaluate(run)
            self.assertEqual(results['baseline']['returncode'], 0)
            self.assertEqual(results['acceptance']['returncode'], 0)


class ChunkRowTests(unittest.TestCase):
    MODEL = 'openai/example'

    def section(self, chunk='C1', session='dlg_1', tier='standard', applied='applied', requested=MODEL,
                observed=MODEL):
        return (f'### {chunk}: Filter\n\n- Status: complete\n- Model tier: {tier}, one-line reason, {applied}\n'
                f'- Requested model: {requested}\n- Observed model: {observed}\n'
                f'- Delegate session: {session}\n\n')

    def delegate(self, session='dlg_1', models=(MODEL,), tiers=('standard',)):
        return {'session': session, 'parent': 'ses_0', 'models': list(models), 'tiers': list(tiers)}

    def assistant(self, mid, input=10, output=2, cost=0.5):
        message = {'id': mid, 'type': 'assistant', 'model': {'providerID': 'openai', 'id': 'example'},
                   'content': [], 'tokens': {'input': input, 'output': output, 'reasoning': 0,
                                             'cache': {'read': 0, 'write': 0}}, 'cost': cost}
        return message

    def rows(self, delegates, messages=None, execution=None):
        report = {'routing': {'tier_models': {}, 'delegates': delegates}}
        return report_mod.chunk_rows(report, messages or {}, execution)

    def test_matched_row_has_no_flags_and_sums_known_values(self):
        messages = {'dlg_1': [self.assistant('a', input=10, output=2, cost=0.5),
                              self.assistant('b', input=20, output=3, cost=0.25)]}
        self.assertEqual(self.rows([self.delegate()], messages, self.section()), [{
            'session': 'dlg_1', 'chunk': 'C1', 'recommended_tier': 'standard', 'kit_applied': 'applied',
            'requested_model': self.MODEL, 'kit_observed_model': self.MODEL, 'observed_models': [self.MODEL],
            'runner_tiers': ['standard'], 'steps': 2, 'input_tokens': 30, 'output_tokens': 5, 'cost': 0.75,
            'flags': []}])

    def test_each_mismatch_produces_its_flag(self):
        cases = [
            (self.section(tier='frontier'), 'kit says applied but observed model maps to tiers standard'),
            (self.section(applied='not applied'), 'kit says not applied but observed model matches the tier'),
            (self.section(requested='openai/other'), 'kit requested model differs from observed'),
            (self.section(observed='openai/other'), 'kit observed model differs from observed'),
        ]
        for execution, flag in cases:
            with self.subTest(flag=flag):
                self.assertEqual(self.rows([self.delegate()], {}, execution)[0]['flags'], [flag])

    def test_no_observed_model_is_flagged_once(self):
        row = self.rows([self.delegate(models=(), tiers=())], {}, self.section())[0]
        self.assertEqual(row['flags'], ['no observed model'])
        self.assertEqual(row['observed_models'], [])

    def test_model_id_must_match_the_whole_id(self):
        row = self.rows([self.delegate()], {}, self.section(requested='openai/example-large'))[0]
        self.assertEqual(row['flags'], ['kit requested model differs from observed'])

    def test_variant_suffix_of_observed_model_still_matches_its_base_id(self):
        delegate = self.delegate(models=(self.MODEL + '#fast',))
        row = self.rows([delegate], {}, self.section())[0]
        self.assertEqual(row['flags'], [])

    def test_explicit_variant_disagreement_flags_requested_and_observed_fields(self):
        delegate = self.delegate(models=(self.MODEL + '#fast',))
        execution = self.section(requested=self.MODEL + '#slow', observed=self.MODEL + '#slow')
        row = self.rows([delegate], {}, execution)[0]
        self.assertEqual(row['flags'], ['kit requested model differs from observed',
                                        'kit observed model differs from observed'])

    def test_explicit_variant_matches_only_the_full_variant(self):
        for observed in (self.MODEL, self.MODEL + '#fast-extra', self.MODEL + '#fast.more'):
            with self.subTest(observed=observed):
                row = self.rows([self.delegate(models=(observed,))], {},
                                self.section(requested=self.MODEL + '#fast', observed=observed))[0]
                self.assertEqual(row['flags'], ['kit requested model differs from observed'])
        row = self.rows([self.delegate(models=(self.MODEL + '#fast',))], {},
                        self.section(requested=self.MODEL + '#fast', observed=self.MODEL + '#fast'))[0]
        self.assertEqual(row['flags'], [])

    def test_variant_field_sentence_punctuation_does_not_change_identity(self):
        delegate = self.delegate(models=(self.MODEL + '#fast',))
        row = self.rows([delegate], {}, self.section(requested='`' + self.MODEL + '#fast`.',
                                                    observed=self.MODEL + '#fast.'))[0]
        self.assertEqual(row['flags'], [])

    def test_unparseable_tier_line_is_none_and_flagged(self):
        execution = self.section(tier='unclear, applied')
        row = self.rows([self.delegate()], {}, execution)[0]
        self.assertIsNone(row['recommended_tier'])
        self.assertEqual(row['kit_applied'], 'applied')
        self.assertEqual(row['flags'], ['recommended tier not parsed'])

    def test_missing_execution_md_leaves_the_chunk_unknown(self):
        for execution in (None, self.section(session='dlg_other')):
            with self.subTest(execution=execution is not None):
                row = self.rows([self.delegate()], {}, execution)[0]
                self.assertIsNone(row['chunk'])
                self.assertIsNone(row['recommended_tier'])
                self.assertIsNone(row['requested_model'])
                self.assertEqual(row['flags'], ['session not found in execution.md'])

    def test_session_id_must_match_exactly_and_not_as_a_prefix(self):
        row = self.rows([self.delegate('dlg_1')], {}, self.section(session='dlg_10'))[0]
        self.assertIsNone(row['chunk'])
        self.assertEqual(row['flags'], ['session not found in execution.md'])

    def test_text_after_the_chunks_is_not_attributed_to_the_last_chunk(self):
        execution = self.section(session='dlg_other') + '## Evidence\n\n- Delegate session: dlg_1\n'
        row = self.rows([self.delegate('dlg_1')], {}, execution)[0]
        self.assertIsNone(row['chunk'])

    def test_session_absent_from_messages_has_zero_steps_and_unknown_telemetry(self):
        row = self.rows([self.delegate()], {}, self.section())[0]
        self.assertEqual((row['steps'], row['input_tokens'], row['output_tokens'], row['cost']), (0, None, None, None))
        self.assertEqual(row['flags'], [])

    def test_message_without_cost_is_left_out_of_the_sum(self):
        messages = {'dlg_1': [self.assistant('a', cost=0.5), self.assistant('b', input=None)]}
        messages['dlg_1'][1].pop('cost')
        messages['dlg_1'][1]['tokens'].pop('input')
        row = self.rows([self.delegate()], messages, self.section())[0]
        self.assertEqual((row['steps'], row['input_tokens'], row['output_tokens'], row['cost']), (2, 10, 4, 0.5))
        messages['dlg_1'][0].pop('cost')
        self.assertIsNone(self.rows([self.delegate()], messages, self.section())[0]['cost'])

    def test_invalid_costs_are_ignored_and_zero_is_a_real_cost(self):
        messages = {'dlg_1': [self.assistant(str(i), cost=value) for i, value in enumerate(
            [-1, float('nan'), True, float('inf'), '0.5', None, 0])]}
        self.assertEqual(self.rows([self.delegate()], messages, self.section())[0]['cost'], 0)
        messages['dlg_1'].append(self.assistant('x', cost=0.25))
        self.assertEqual(self.rows([self.delegate()], messages, self.section())[0]['cost'], 0.25)

    def test_two_delegates_in_one_chunk_give_two_rows(self):
        execution = self.section(session='dlg_1 and dlg_2 (escalation)')
        delegates = [self.delegate('dlg_1'), self.delegate('dlg_2', models=('openai/big',), tiers=('frontier',))]
        rows = self.rows(delegates, {}, execution)
        self.assertEqual([(r['session'], r['chunk']) for r in rows], [('dlg_1', 'C1'), ('dlg_2', 'C1')])
        self.assertEqual(rows[0]['flags'], [])
        self.assertIn('kit says applied but observed model maps to tiers frontier', rows[1]['flags'])

    def test_read_execution_refuses_symlinks_and_oversized_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = Path(tmp) / 'run'
            folder = run / 'workspace/.sdlc/task-filtering'
            folder.mkdir(parents=True)
            self.assertIsNone(report_mod.read_execution(run, 'task-filtering'))
            target = Path(tmp) / 'outside.md'
            target.write_text(self.section())
            os.symlink(target, folder / 'execution.md')
            self.assertIsNone(report_mod.read_execution(run, 'task-filtering'))
            (folder / 'execution.md').unlink()
            (folder / 'execution.md').write_bytes(b'a' * (report_mod.EXECUTION_LIMIT + 1))
            self.assertIsNone(report_mod.read_execution(run, 'task-filtering'))
            (folder / 'execution.md').write_bytes(b'x\xff' + b'a' * (report_mod.EXECUTION_LIMIT - 2))
            self.assertIn('x�', report_mod.read_execution(run, 'task-filtering'))
            self.assertIsNone(report_mod.read_execution(run, '../task-filtering'))

    def test_collect_reads_execution_and_chunk_rows_only_for_routing(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = Path(tmp)
            folder = run / 'workspace/.sdlc/task-filtering'
            folder.mkdir(parents=True)
            (folder / 'execution.md').write_text(self.section())
            (run / 'messages.json').write_text(json.dumps({'dlg_1': [self.assistant('a')]}))
            plain = {'scenario': 'task-filtering', 'sessions': {}}
            (run / 'report.json').write_text(json.dumps(plain))
            report, _, _ = report_mod.collect(run)
            self.assertNotIn('chunk_rows', report)
            routed = dict(plain, routing={'tier_models': {}, 'delegates': [self.delegate()]})
            (run / 'report.json').write_text(json.dumps(routed))
            report, _, _ = report_mod.collect(run)
            self.assertEqual([r['chunk'] for r in report['chunk_rows']], ['C1'])
            self.assertEqual(report['chunk_rows'][0]['steps'], 1)

    def routed_report(self, execution):
        report = {'scenario': 'task-filtering', 'routing': {'tier_models': {}, 'delegates': [self.delegate()]}}
        report['chunk_rows'] = self.rows([self.delegate()], {'dlg_1': [self.assistant('a')]}, execution)
        return report

    def test_text_and_html_show_the_table_with_routing(self):
        report = self.routed_report(self.section())
        text = report_mod.text_report(Path('run-x'), report, [], [])
        self.assertIn('Delegated chunks', text)
        self.assertIn('C1', text)
        self.assertIn('$0.5000', text)
        html_text = report_mod.html_report(Path('run-x'), report, [], [])
        self.assertIn('<h2>Delegated chunks</h2>', html_text)
        self.assertIn('<td>C1</td>', html_text)

    def test_text_and_html_omit_the_table_without_routing(self):
        report = {'scenario': 'task-filtering', 'outcome': 'passed', 'sessions': {}}
        self.assertNotIn('Delegated chunks', report_mod.text_report(Path('run-x'), report, [], []))
        self.assertNotIn('Delegated chunks', report_mod.html_report(Path('run-x'), report, [], []))

    def test_unknown_telemetry_renders_as_not_known_not_zero(self):
        report = self.routed_report(self.section())
        report['chunk_rows'][0]['cost'] = None
        report['chunk_rows'][0]['input_tokens'] = None
        text = report_mod.text_report(Path('run-x'), report, [], [])
        row = [line for line in text.splitlines() if line.startswith('C1')][0]
        self.assertIn('n/a', row)
        self.assertNotIn('$0.0000', row)


class CostByTierTests(unittest.TestCase):
    def row(self, tiers=('standard',), recommended='standard', steps=1, input=10, output=2, cost=0.5):
        return {'session': 'dlg', 'chunk': 'C1', 'recommended_tier': recommended, 'kit_applied': 'applied',
                'requested_model': None, 'kit_observed_model': None, 'observed_models': [],
                'runner_tiers': list(tiers), 'steps': steps, 'input_tokens': input, 'output_tokens': output,
                'cost': cost, 'flags': []}

    def by(self, groups, name):
        return [g for g in groups if g['tier'] == name][0]

    def routed(self, rows, delegate=None, workflow=None, responder=None):
        report = {'scenario': 'task-filtering', 'routing': {'tier_models': {}, 'delegates': []},
                  'chunk_rows': rows}
        if delegate is not None:
            report['delegate_usage'] = {'observed_cost_usd': delegate}
        if workflow is not None:
            report['workflow_usage'] = {'observed_cost_usd': workflow}
        if responder is not None:
            report['responder_usage'] = {'observed_cost_usd': responder}
        return report

    def test_per_tier_costs_sum_to_the_total_of_known_row_costs(self):
        rows = [self.row(('low-cost',), cost=0.1), self.row(('standard',), cost=0.25),
                self.row(('standard',), cost=None), self.row(('frontier',), cost=0.75),
                self.row(('frontier',), cost=0.5)]
        groups = report_mod.cost_by_tier(rows)
        known_total = sum(r['cost'] for r in rows if r['cost'] is not None)
        self.assertAlmostEqual(sum(g['cost'] for g in groups if g['cost'] is not None), known_total)
        self.assertAlmostEqual(self.by(groups, 'frontier')['cost'], 1.25)
        self.assertEqual((self.by(groups, 'standard')['chunks'], self.by(groups, 'standard')['cost_unknown_rows']),
                         (2, 1))

    def test_tier_without_any_cost_reports_none_not_zero(self):
        rows = [self.row(('frontier',), cost=None), self.row(('frontier',), cost=None), self.row(cost=0.5)]
        groups = report_mod.cost_by_tier(rows)
        frontier = self.by(groups, 'frontier')
        self.assertIsNone(frontier['cost'])
        self.assertEqual(frontier['cost_unknown_rows'], 2)
        self.assertEqual(frontier['chunks'], 2)
        self.assertEqual(self.by(groups, 'standard')['cost'], 0.5)

    def test_group_sums_steps_and_tokens_over_known_values(self):
        rows = [self.row(steps=2, input=10, output=None), self.row(steps=3, input=None, output=4)]
        group = report_mod.cost_by_tier(rows)[0]
        self.assertEqual((group['steps'], group['input_tokens'], group['output_tokens']), (5, 10, 4))
        rows = [self.row(input=None, output=None)]
        group = report_mod.cost_by_tier(rows)[0]
        self.assertEqual((group['input_tokens'], group['output_tokens']), (None, None))

    def test_rows_sharing_a_model_group_under_joined_sorted_tiers(self):
        groups = report_mod.cost_by_tier([self.row(('standard', 'low-cost')), self.row(('low-cost', 'standard'))])
        self.assertEqual([g['tier'] for g in groups], ['low-cost+standard'])
        self.assertEqual(groups[0]['chunks'], 2)

    def test_rows_without_tiers_go_to_unmapped_last(self):
        rows = [self.row(()), self.row(('frontier',)), self.row(('frontier', 'low-cost'))]
        groups = report_mod.cost_by_tier(rows)
        self.assertEqual([g['tier'] for g in groups], ['frontier', 'frontier+low-cost', 'unmapped'])
        self.assertEqual(self.by(groups, 'unmapped')['chunks'], 1)

    def test_order_is_low_cost_standard_frontier_then_combined_then_unmapped(self):
        names = ['unmapped', 'standard+frontier', 'frontier', 'standard', 'low-cost+standard', 'low-cost']
        rows = [self.row(() if n == 'unmapped' else tuple(n.split('+'))) for n in names]
        self.assertEqual([g['tier'] for g in report_mod.cost_by_tier(rows)],
                         ['low-cost', 'standard', 'frontier', 'frontier+standard', 'low-cost+standard', 'unmapped'])

    def test_only_tiers_with_rows_appear(self):
        groups = report_mod.cost_by_tier([self.row(('standard',))])
        self.assertEqual([g['tier'] for g in groups], ['standard'])
        self.assertEqual(report_mod.cost_by_tier([]), [])

    def test_recommended_tier_grouping_maps_none_to_not_parsed(self):
        rows = [self.row(('standard',), recommended='frontier', cost=0.5), self.row(('low-cost',), recommended=None,
                cost=0.25), self.row(('standard',), recommended='low-cost', cost=None)]
        groups = report_mod.cost_by_recommended_tier(rows)
        self.assertEqual([g['tier'] for g in groups], ['low-cost', 'frontier', 'not parsed'])
        self.assertEqual(self.by(groups, 'not parsed')['cost'], 0.25)
        self.assertIsNone(self.by(groups, 'low-cost')['cost'])
        self.assertEqual(self.by(groups, 'low-cost')['cost_unknown_rows'], 1)

    def test_delegate_workflow_and_responder_costs_stay_on_separate_lines(self):
        report = self.routed([self.row(cost=0.3)], delegate=0.3, workflow=1.0, responder=0.5)
        lines = report_mod.text_report(Path('run-x'), report, [], []).splitlines()
        self.assertIn('delegate cost (delegate sessions): $0.3000', lines)
        self.assertIn('workflow cost (workflow sessions): $1.0000', lines)
        self.assertIn('responder cost (responder sessions): $0.5000', lines)
        self.assertEqual(sum(line.startswith('delegate cost') for line in lines), 1)

    def test_unknown_totals_print_as_n_a(self):
        report = self.routed([self.row(cost=0.3)], delegate=0.3)
        lines = report_mod.text_report(Path('run-x'), report, [], []).splitlines()
        self.assertIn('workflow cost (workflow sessions): n/a', lines)
        self.assertIn('responder cost (responder sessions): n/a', lines)

    def test_mismatch_note_appears_only_when_both_totals_are_known_and_differ(self):
        note = report_mod.TIER_NOTE
        cases = [(self.routed([self.row(cost=0.3)], delegate=0.3), False),
                 (self.routed([self.row(cost=0.3)], delegate=0.4), True),
                 (self.routed([self.row(cost=None)], delegate=0.4), False),
                 (self.routed([self.row(cost=0.3)], delegate=None), False),
                 (self.routed([self.row(cost=0.3)], delegate=0.3 + 1e-12), False)]
        for report, expected in cases:
            with self.subTest(expected=expected, rows=report['chunk_rows'][0]['cost'],
                              delegate=report['delegate_usage']['observed_cost_usd']
                              if 'delegate_usage' in report else None):
                self.assertEqual(note in report_mod.text_report(Path('run-x'), report, [], []), expected)
                self.assertEqual(note in report_mod.html_report(Path('run-x'), report, [], []), expected)

    def test_text_and_html_show_the_section_with_both_tables_when_routing(self):
        report = self.routed([self.row(('frontier',), recommended='standard', cost=0.5)], delegate=0.5)
        text = report_mod.text_report(Path('run-x'), report, [], [])
        self.assertIn('Cost by tier', text)
        self.assertIn('by recommended tier', text)
        self.assertIn('frontier', text)
        html_text = report_mod.html_report(Path('run-x'), report, [], [])
        self.assertIn('<h2>Cost by tier</h2>', html_text)
        self.assertIn('<h3>by recommended tier</h3>', html_text)
        self.assertIn('delegate cost (delegate sessions): $0.5000', html_text)

    def test_section_is_absent_without_routing_in_text_and_html(self):
        report = {'scenario': 'task-filtering', 'outcome': 'passed', 'sessions': {},
                  'delegate_usage': {'observed_cost_usd': 0.5}, 'chunk_rows': [self.row(cost=0.5)]}
        self.assertNotIn('Cost by tier', report_mod.text_report(Path('run-x'), report, [], []))
        self.assertNotIn('Cost by tier', report_mod.html_report(Path('run-x'), report, [], []))


REFERENCE_SOLUTION = ROOT / 'tests/reference/task_api_priority.py'
# (chunk title, kit tier, kit applied, kit requested and observed model) for delegates dlg_1..dlg_3.
ROUTING_CHUNKS = [('Priority field', 'low-cost', 'applied', 'openai/small'),
                  ('Sorting and filtering', 'standard', 'applied', 'openai/mid'),
                  ('CSV export', 'frontier', 'applied', 'openai/big')]
# The kit claims 'standard' for C3 while its delegate ran on the frontier model: the one deliberate disagreement.
ONE_DISAGREEMENT = ROUTING_CHUNKS[:2] + [('CSV export', 'standard', 'applied', 'openai/big')]


def phase_of(text):
    if 'Run ONLY the sdlc-' not in text:
        return None
    return text.split('Run ONLY the sdlc-')[1].split()[0].rstrip('.')


class RoutingFakeAPI(DelegateFakeAPI):
    """Routing double for the filtering and priority-export scenarios; it never calls a provider.

    On the execute prompt it spawns one delegate per entry of delegate_models (dlg_1, dlg_2, ...), each with its
    own cost and input tokens, and writes a kit execution.md whose chunk sections name those sessions.
    priority-export gets its own artifact folder and the reference solution; filtering keeps FakeAPI's behavior.
    """
    def __init__(self, run, scenario, delegate_models, kit_chunks, costs=(0.1, 0.2, 0.4), tokens=(100, 200, 300)):
        super().__init__(run)
        self.scenario = scenario
        self.folder = 'task-priority-export' if scenario == 'priority-export' else 'task-filtering'
        self.delegate_models, self.kit_chunks = delegate_models, kit_chunks
        self.costs, self.delegate_tokens = costs, tokens

    def call(self, method, path, body=None):
        if method != 'POST' or not path.endswith('/prompt'):
            return super().call(method, path, body)
        phase = phase_of(body['text'])
        if phase == 'execute' and not self.spawned:
            self.spawn(path.split('/')[3])
        if self.scenario == 'priority-export':
            result = self.priority_prompt(path, body, phase)
        else:
            result = super().call(method, path, body)
        if phase == 'execute':
            self.write_execution()
        return result

    def spawn(self, parent):
        self.spawned = True
        for index, (model, cost, tokens) in enumerate(zip(self.delegate_models, self.costs, self.delegate_tokens), 1):
            child = f'dlg_{index}'
            self.add_child(child, parent, tuple(model.split('/', 1)))
            self.sessions[child][0]['cost'] = cost
            self.sessions[child][0]['tokens']['input'] = tokens

    def priority_prompt(self, path, body, phase):
        sid = path.split('/')[3]
        self.prompts.append(body['text'])
        mid = 'msg_' + str(len(self.prompts))
        self.sessions[sid].append({'id': mid, 'type': 'user', 'content': []})
        folder = self.run / 'workspace/.sdlc' / self.folder
        folder.mkdir(parents=True, exist_ok=True)
        if phase in bench.ARTIFACTS and phase != 'execute':
            (folder / bench.ARTIFACTS[phase]).write_text('# Artifact\n- Status: complete\n')
        if phase == 'execute':
            (self.run / 'workspace/task_api.py').write_bytes(REFERENCE_SOLUTION.read_bytes())
        message = {'id': mid + '_a', 'type': 'assistant', 'model': {'providerID': 'openai', 'id': 'example'},
                   'time': {'completed': 1}, 'content': [{'type': 'text', 'text': 'Done'}],
                   'tokens': {'input': 10, 'output': 2, 'reasoning': 0, 'cache': {'read': 0, 'write': 0}},
                   'cost': 0.01}
        self.sessions[sid] += [message, {'id': mid + '_i', 'type': 'idle', 'outcome': 'succeeded'}]
        return {'data': {'id': mid}}

    def write_execution(self):
        folder = self.run / 'workspace/.sdlc' / self.folder
        folder.mkdir(parents=True, exist_ok=True)
        lines = ['# Execution', '', '- Status: complete', '']
        for index, (title, tier, applied, model) in enumerate(self.kit_chunks, 1):
            lines += [f'### C{index}: {title}', '', '- Status: complete',
                      f'- Model tier: {tier}, one-line reason, {applied}', f'- Requested model: {model}',
                      f'- Observed model: {model}', f'- Delegate session: dlg_{index}', '']
        (folder / 'execution.md').write_text('\n'.join(lines))


class RoutingIntegrationTests(unittest.TestCase):
    """Fake-server end-to-end routing runs through execute_run and report.py; no provider or OpenCode process."""
    TIER_MODELS = {'low-cost': 'openai/small', 'standard': 'openai/mid', 'frontier': 'openai/big'}
    DELEGATES = ['openai/small', 'openai/mid', 'openai/big']
    INLINE_KEYS = {'schema_version', 'scenario', 'action', 'backend', 'started_at', 'outcome', 'requested_model',
                   'requested_responder_model', 'limits', 'limitations', 'initial_evaluation', 'preflight', 'phases',
                   'clarifications', 'sessions', 'workflow_usage', 'responder_usage', 'delegate_usage',
                   'status_tracking', 'elapsed_seconds', 'finished_at', 'evaluation'}

    def args(self, **overrides):
        return SimpleNamespace(**(dict(action='run', backend='opencode', use_opencode_auth=False,
            model='openai/example', responder_model=None, timeout=5, max_steps=100, max_clarifications=2,
            max_cost_usd=2, tier_models=self.TIER_MODELS) | overrides))

    def prepared(self, tmp, scenario):
        return bench.prepare(Path(tmp), ROOT, 'openai/example', tier_models=self.TIER_MODELS, scenario=scenario)

    def run_fake(self, run, api, args):
        with patch.object(bench, 'Server') as server, \
                patch.object(bench, 'preflight', return_value={'model_calls': 0}):
            server.return_value.__enter__.return_value = SimpleNamespace(api=api)
            return bench.execute_run(run, 'unused', {}, args)

    def test_filtering_routed_run_passes_and_keeps_delegate_usage_separate(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = self.prepared(tmp, 'filtering')
            api = RoutingFakeAPI(run, 'filtering', self.DELEGATES, ROUTING_CHUNKS)
            report = self.run_fake(run, api, self.args())
            self.assertEqual(report['outcome'], 'passed', report.get('reason'))
            self.assertEqual(report['scenario'], 'task-filtering')
            self.assertEqual(report['routing']['tier_models'], self.TIER_MODELS)
            self.assertEqual([(d['session'], d['tiers']) for d in report['routing']['delegates']],
                             [('dlg_1', ['low-cost']), ('dlg_2', ['standard']), ('dlg_3', ['frontier'])])
            self.assertTrue(any('Execute delegated:' in p for p in api.prompts))
            self.assertFalse(any('Execute inline.' in p for p in api.prompts))
            messages = json.loads((run / 'messages.json').read_text())
            delegate_messages = [m for d in report['routing']['delegates'] for m in messages[d['session']]
                                 if m['type'] == 'assistant']
            self.assertEqual(report['delegate_usage']['model_steps'], len(delegate_messages))
            self.assertEqual(report['delegate_usage']['model_steps'], 3)
            self.assertAlmostEqual(report['delegate_usage']['cost_usd'], sum(m['cost'] for m in delegate_messages))
            self.assertAlmostEqual(report['delegate_usage']['cost_usd'], 0.7)
            self.assertEqual(report['delegate_usage']['tokens']['input'],
                             sum(m['tokens']['input'] for m in delegate_messages))
            # Six workflow phase turns only; delegate messages are not counted in workflow or responder usage.
            self.assertEqual(report['workflow_usage']['model_steps'], 6)
            self.assertAlmostEqual(report['workflow_usage']['cost_usd'], 0.06)
            self.assertEqual(report['workflow_usage']['tokens']['input'], 60)
            self.assertEqual(report['responder_usage']['model_steps'], 0)
            collected, _, _ = report_mod.collect(run)
            self.assertEqual([r['flags'] for r in collected['chunk_rows']], [[], [], []])

    def test_priority_export_routed_run_passes_with_three_tiers_and_reports_them(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = self.prepared(tmp, 'priority-export')
            api = RoutingFakeAPI(run, 'priority-export', self.DELEGATES, ONE_DISAGREEMENT)
            report = self.run_fake(run, api, self.args())
            self.assertEqual(report['outcome'], 'passed', report.get('reason'))
            self.assertEqual(report['scenario'], 'task-priority-export')
            self.assertEqual([(d['session'], d['tiers']) for d in report['routing']['delegates']],
                             [('dlg_1', ['low-cost']), ('dlg_2', ['standard']), ('dlg_3', ['frontier'])])
            collected, flow, phases = report_mod.collect(run)
            rows = collected['chunk_rows']
            self.assertEqual([(r['session'], r['chunk']) for r in rows],
                             [('dlg_1', 'C1'), ('dlg_2', 'C2'), ('dlg_3', 'C3')])
            self.assertEqual([r['flags'] for r in rows],
                             [[], [], ['kit says applied but observed model maps to tiers frontier']])
            by_tier = {g['tier']: g for g in report_mod.cost_by_tier(rows)}
            self.assertEqual(list(by_tier), ['low-cost', 'standard', 'frontier'])
            self.assertEqual([by_tier[t]['chunks'] for t in ('low-cost', 'standard', 'frontier')], [1, 1, 1])
            self.assertAlmostEqual(by_tier['low-cost']['cost'], 0.1)
            self.assertAlmostEqual(by_tier['standard']['cost'], 0.2)
            self.assertAlmostEqual(by_tier['frontier']['cost'], 0.4)
            # The kit's own tiers put C2 and C3 under standard, so the recommended split differs from the runner's.
            by_recommended = {g['tier']: g for g in report_mod.cost_by_recommended_tier(rows)}
            self.assertEqual(list(by_recommended), ['low-cost', 'standard'])
            self.assertAlmostEqual(by_recommended['standard']['cost'], 0.6)
            self.assertEqual(by_recommended['standard']['chunks'], 2)
            text = report_mod.text_report(run, collected, flow, phases)
            self.assertIn('Delegated chunks', text)
            self.assertIn('Cost by tier', text)
            self.assertIn('kit says applied but observed model maps to tiers frontier', text)
            self.assertIn('delegate cost (delegate sessions): $0.7000', text)
            self.assertNotIn(report_mod.TIER_NOTE, text)

    def test_unmapped_delegate_fails_both_scenarios_and_is_still_recorded(self):
        for scenario in ('filtering', 'priority-export'):
            with self.subTest(scenario=scenario), tempfile.TemporaryDirectory() as tmp:
                run = self.prepared(tmp, scenario)
                models = ['openai/small', 'openai/mid', 'ollama/other']
                api = RoutingFakeAPI(run, scenario, models, ROUTING_CHUNKS)
                report = self.run_fake(run, api, self.args())
                self.assertNotEqual(report['outcome'], 'passed')
                self.assertEqual(report['reason'], 'delegate used an unmapped model: ollama/other')
                recorded = {d['session']: d for d in report['routing']['delegates']}
                self.assertEqual(recorded['dlg_3'], {'session': 'dlg_3', 'parent': 'ses_0',
                                                     'models': ['ollama/other'], 'tiers': []})
                self.assertEqual(recorded['dlg_1']['tiers'], ['low-cost'])
                written = json.loads((run / 'report.json').read_text())
                self.assertEqual((written['outcome'], written['reason']), (report['outcome'], report['reason']))
                self.assertIn('dlg_3', json.loads((run / 'messages.json').read_text()))

    def test_inline_filtering_run_keeps_report_keys_and_minimal_profile(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = bench.prepare(Path(tmp), ROOT, 'openai/example')
            config = json.loads((run / 'config/opencode/opencode.json').read_text())
            self.assertEqual(sorted(config['agents']), ['benchmark', 'scenario-user'])
            self.assertFalse(any('subagent' in json.dumps(p) for p in config['policies']))
            api = FakeAPI(run)
            report = self.run_fake(run, api, self.args(tier_models=None))
            self.assertEqual(report['outcome'], 'passed', report.get('reason'))
            self.assertEqual(report['scenario'], 'task-filtering')
            self.assertEqual(set(report), self.INLINE_KEYS)
            self.assertNotIn('routing', report)
            self.assertEqual(report['delegate_usage']['model_steps'], 0)
            self.assertIn('First slice denies delegation; no child-session usage is expected.', report['limitations'])
            self.assertFalse(any('Execute delegated:' in p for p in api.prompts))
            self.assertTrue(any('Execute inline.' in p for p in api.prompts))

    def test_refused_tier_models_stop_before_any_run_directory_is_created(self):
        # Same order as main(): parse the mapping, check providers, then prepare. A refusal must stop before prepare.
        cases = {
            'missing tier': (['low-cost=openai/small', 'standard=openai/mid'], 'missing tier'),
            'other provider': (['low-cost=ollama/small', 'standard=openai/mid', 'frontier=openai/big'],
                               'same provider'),
        }
        for name, (values, message) in cases.items():
            with self.subTest(name), tempfile.TemporaryDirectory() as tmp, \
                    patch.object(bench, 'prepare') as prepare:
                output = Path(tmp) / 'runs'
                with self.assertRaisesRegex(bench.BenchmarkError, message):
                    tiers = bench.parse_tier_models(values)
                    bench.check_tier_providers('openai/example', tiers)
                    bench.prepare(output, ROOT, 'openai/example', tier_models=tiers)
                prepare.assert_not_called()
                self.assertFalse(output.exists())


if __name__ == '__main__':
    unittest.main()
