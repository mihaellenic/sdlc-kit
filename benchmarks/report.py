#!/usr/bin/env python3
"""Render a finished benchmark run directory as text tables and a self-contained HTML report.

    python3 benchmarks/report.py                 # newest run under benchmarks/runs
    python3 benchmarks/report.py RUN_DIR [--no-html] [--output FILE]

Reads report.json, phases.json and messages.json only. A routing run also reads the kit's execution.md
for its per-chunk table. Charts are inline SVG. A chart or column is shown only when the run carries the
data for it; unmeasured calls are flagged, never zero-filled.
"""
import argparse
import html
import json
import math
import re
import sys
from pathlib import Path

RUNS = Path(__file__).resolve().parent / 'runs'
TOKEN_KEYS = ('input', 'output', 'reasoning', 'cache_read', 'cache_write')
COLORS = ['#4e79a7', '#f28e2b', '#59a14f', '#e15759', '#76b7b2', '#b07aa1', '#edc948', '#9c755f']
SCENARIO_ID = r'[a-z0-9][a-z0-9-]*'  # same pattern as runner.py
EXECUTION_LIMIT = 1_000_000  # bytes
CHUNK_HEADING = re.compile(r'### (C\d+)(?!\w)')
MARKDOWN_HEADING = re.compile(r'#{1,6}(?:\s|$)')
TIER_WORD = re.compile(r'(?<![\w-])(low-cost|standard|frontier)(?![\w-])')
CHUNK_HEADERS = ['chunk', 'kit tier', 'kit applied', 'kit requested', 'kit observed', 'runner observed',
                 'runner tier', 'steps', 'input', 'output', 'cost', 'flags']


def load(path):
    try:
        return json.loads(path.read_text())
    except (OSError, ValueError):
        return None


def fmt(value, digits=0, prefix=''):
    if value is None:
        return 'n/a'
    return prefix + (f'{value:,.{digits}f}' if digits else f'{int(value):,}')


def seconds(value):
    if value is None:
        return 'n/a'
    return f'{int(value // 60)}m {value % 60:02.0f}s' if value >= 60 else f'{value:.0f}s'


def tool_stats(messages):
    """Per tool name: calls and failures, from the workflow session messages."""
    stats = {}
    for message in messages:
        if message.get('type') != 'assistant' or not isinstance(message.get('content'), list):
            continue
        for part in message['content']:
            if part.get('type') == 'tool':
                row = stats.setdefault(part.get('name') or 'unknown', [0, 0])
                row[0] += 1
                state = part.get('state') or {}
                row[1] += (state.get('status') or state.get('type')) == 'error'
    return stats


def tool_calls(messages, phases):
    """Every tool call in order: phase, tool, what it ran, outcome, and the reason when it failed."""
    steps = [m for m in messages if m.get('type') == 'assistant']
    labels = []
    for phase in phases:
        labels += [phase['phase']] * ((phase.get('workflow_usage') or {}).get('model_steps') or 0)
    labels += [labels[-1] if labels else '?'] * (len(steps) - len(labels))
    calls = []
    for message, label in zip(steps, labels):
        for part in message.get('content') if isinstance(message.get('content'), list) else []:
            if part.get('type') != 'tool':
                continue
            state = part.get('state') if isinstance(part.get('state'), dict) else {}
            data = state.get('input') if isinstance(state.get('input'), dict) else {}
            meta = state.get('metadata') if isinstance(state.get('metadata'), dict) else {}
            status = state.get('status') or state.get('type')
            exit_code = meta.get('exit')
            detail = state.get('error') if isinstance(state.get('error'), dict) else {}
            if status == 'error':
                reason = detail.get('message') or text_of(state.get('content'))
                outcome = 'blocked' if detail.get('type') == 'permission.rejected' else 'error'
            elif type(exit_code) is int and exit_code != 0 and not (exit_code == 1 and is_diff(data)):
                outcome, reason = f'exit {exit_code}', text_of(state.get('content'))
            else:
                outcome, reason = 'ok', ''
            what = data.get('command') or data.get('path') or data.get('filePath') or data.get('pattern') or \
                data.get('id') or ''
            calls.append({'phase': label, 'tool': part.get('name') or 'unknown', 'what': str(what),
                          'outcome': outcome, 'reason': reason})
    return calls


def is_diff(data):
    # `git diff --no-index` and `diff` exit 1 when the files differ; that is a result, not a failure.
    return str(data.get('command', '')).lstrip().startswith(('git diff', 'diff '))


def text_of(content):
    if isinstance(content, str):
        return content.strip()
    if isinstance(content, list):
        return '\n'.join(c.get('text', '') for c in content if isinstance(c, dict)).strip()
    if isinstance(content, dict):
        return str(content.get('message') or '')
    return ''


def one_line(text, limit=160):
    text = ' '.join(str(text).split())
    return text if len(text) <= limit else text[:limit - 1] + '…'


def step_series(messages, phases):
    """(step_index, phase, cost, seconds) per assistant step; phase from each phase's step count."""
    steps = [m for m in messages if m.get('type') == 'assistant']
    labels = []
    for phase in phases:
        labels += [phase['phase']] * ((phase.get('workflow_usage') or {}).get('model_steps') or 0)
    labels += [labels[-1] if labels else '?'] * (len(steps) - len(labels))
    rows = []
    for message, label in zip(steps, labels):
        t = message.get('time') or {}
        duration = (t['completed'] - t['created']) / 1000 if {'created', 'completed'} <= set(t) else None
        rows.append((label, message.get('cost'), duration))
    return rows


def table(headers, rows, right=()):
    widths = [max(len(str(c)) for c in col) for col in zip(headers, *rows)]
    def line(cells):
        return '  '.join(str(c).rjust(w) if i in right else str(c).ljust(w)
                         for i, (c, w) in enumerate(zip(cells, widths)))
    return '\n'.join([line(headers), line(['-' * w for w in widths])] + [line(r) for r in rows])


def collect(run):
    report = load(run / 'report.json')
    if not isinstance(report, dict):
        raise SystemExit(f'{run}: no readable report.json (run unfinished?)')
    messages = load(run / 'messages.json') or {}
    workflow_ids = [sid for sid, s in (report.get('sessions') or {}).items() if s.get('role') == 'workflow']
    flow = [m for sid in workflow_ids for m in messages.get(sid, [])] if isinstance(messages, dict) else []
    phases = report.get('phases') or []
    report['recomputed_phases'] = recompute_phases(flow, phases)
    if report.get('routing'):
        report['chunk_rows'] = chunk_rows(report, messages, read_execution(run, report.get('scenario')))
    return report, flow, phases


def recompute_phases(flow, phases):
    """Recompute each phase from final messages, in order, by the step counts the runner recorded.

    Older runners snapshotted a phase before its last message finished streaming, which left that
    message's tokens and cost out of the phase. Returns the phase names whose figures changed.
    """
    steps = [m for m in flow if m.get('type') == 'assistant']
    if not steps or sum((p.get('workflow_usage') or {}).get('model_steps') or 0 for p in phases) != len(steps):
        return []
    changed, start = [], 0
    for phase in phases:
        usage = phase.get('workflow_usage') or {}
        segment = steps[start:start + usage['model_steps']]
        start += usage['model_steps']
        tokens = {k: sum_known(segment, lambda m, k=k: token(m, k)) for k in TOKEN_KEYS}
        cost = sum_known(segment, lambda m: m.get('cost'))
        tools = [c for m in segment for c in m.get('content') or [] if isinstance(c, dict) and c.get('type') == 'tool']
        failed = sum('error' in ((c.get('state') or {}).get('status'), (c.get('state') or {}).get('type'))
                     for c in tools)
        fresh = {'tokens': tokens, 'observed_cost_usd': cost, 'tool_failures': failed}
        if any(usage.get(k) != v for k, v in fresh.items()):
            changed.append(phase['phase'])
        usage.update(fresh)
        usage['unmeasured'] = {k: sum(token(m, k) is None for m in segment) for k in TOKEN_KEYS} | {
            'cost': sum(not valid(m.get('cost')) for m in segment)}
    return changed


def token(message, key):
    t = message.get('tokens') if isinstance(message.get('tokens'), dict) else {}
    cache = t.get('cache') if isinstance(t.get('cache'), dict) else {}
    value = cache.get(key[6:]) if key.startswith('cache_') else t.get(key)
    return value if type(value) is int else None


def sum_known(items, get):
    known = [v for v in (get(m) for m in items) if valid(v)]
    return sum(known) if known else None


def phase_rows(phases):
    rows = []
    for p in phases:
        w = p.get('workflow_usage') or {}
        t = w.get('tokens') or {}
        un = w.get('unmeasured') or {}
        flag = sum(v for v in un.values() if v) and '*' or ''
        rows.append([p['phase'], seconds(p.get('elapsed_seconds')), p.get('structural_gate') or '',
                     fmt(w.get('model_steps')), fmt(w.get('tool_calls')), fmt(t.get('input')),
                     fmt(t.get('output')), fmt(t.get('cache_read')),
                     fmt(w.get('observed_cost_usd'), 4, '$') + flag, ', '.join(w.get('models') or [])])
    return rows


PHASE_HEADERS = ['phase', 'time', 'gate', 'steps', 'tools', 'input', 'output', 'cache read', 'cost', 'model']


def coverage_notes(report):
    notes = []
    for scope, usage in [(p['phase'], p.get('workflow_usage')) for p in report.get('phases') or []] + [
            ('run total', report.get('workflow_usage'))]:
        un = (usage or {}).get('unmeasured') or {}
        missing = {k: v for k, v in un.items() if v}
        if missing:
            steps = (usage or {}).get('model_steps')
            notes.append(f'{scope}: not measured on some of {steps} calls: ' +
                         ', '.join(f'{k} ({v})' for k, v in missing.items()))
    return notes


def consistency(report, flow, phases):
    """Cross-checks between the runner's report, the raw messages and the kit's own status.json."""
    found = []
    w = report.get('workflow_usage') or {}
    changed = report.get('recomputed_phases') or []
    if changed:
        found.append('Per-phase figures in report.json differed from messages.json for ' + ', '.join(changed) +
                     " (tokens or cost of the phase's last message arrived after the snapshot, or failed tools "
                     'were not counted); shown here recomputed.')
    for label, key in (('model steps', 'model_steps'), ('tool calls', 'tool_calls')):
        parts = sum((p.get('workflow_usage') or {}).get(key) or 0 for p in phases)
        if w.get(key) is not None and parts != w[key]:
            found.append(f'Phase {label} sum to {parts} but the run total is {w[key]}.')
    recount = tool_stats(flow)
    failed = sum(f for _, f in recount.values())
    if failed != (w.get('tool_failures') or 0):
        found.append(f'report.json says {w.get("tool_failures")} tool failures; messages.json has {failed} '
                     f'({", ".join(f"{n} {f}" for n, (_, f) in recount.items() if f)}).')
    for key in ('input', 'output', 'cache_read'):
        parts = sum(((p.get('workflow_usage') or {}).get('tokens') or {}).get(key) or 0 for p in phases)
        total = (w.get('tokens') or {}).get(key)
        if total is not None and parts != total:
            found.append(f'Phase {key} tokens sum to {parts:,} but the run total is {total:,}.')
    cost = sum((p.get('workflow_usage') or {}).get('observed_cost_usd') or 0 for p in phases)
    if w.get('observed_cost_usd') is not None and abs(cost - w['observed_cost_usd']) > 1e-6:
        found.append(f'Phase costs sum to ${cost:.4f} but the run total is ${w["observed_cost_usd"]:.4f}.')
    observed = {m for p in phases for m in (p.get('workflow_usage') or {}).get('models') or []}
    for feature, info in (report.get('status_tracking') or {}).items():
        recorded = info.get('models_by_phase') or {}
        ran = [p['phase'] for p in phases]
        gaps = [n for n in ran if n not in recorded and n != 'status']
        if info.get('usage_events', 0) == 0:
            found.append(f'{feature}: the kit recorded no model usage events.')
        elif gaps:
            found.append(f'{feature}: no model recorded by the kit for ' + ', '.join(gaps) + '.')
        base = {m.split('#')[0] for m in observed}
        for phase, names in recorded.items():
            wrong = sorted({n for n in names if n not in base and not n.startswith('unknown')})
            if wrong:
                found.append(f'{feature}/{phase}: the kit recorded {", ".join(wrong)}, runner observed '
                             f'{", ".join(sorted(base))}.')
    return found


def valid_cost(value):
    return type(value) in (int, float) and math.isfinite(value) and value >= 0


def known_sum(values):
    known = [v for v in values if valid_cost(v)]
    return sum(known) if known else None


def read_execution(run, scenario):
    """The run's kit execution.md for this scenario, or None. Symlinks are refused; reads stop at the limit."""
    if not isinstance(scenario, str) or not re.fullmatch(SCENARIO_ID, scenario):
        return None
    path = run / 'workspace' / '.sdlc' / scenario / 'execution.md'
    current = run
    for part in path.relative_to(run).parts:
        current = current / part
        if current.is_symlink():
            return None
    try:
        with path.open('rb') as handle:
            data = handle.read(EXECUTION_LIMIT + 1)
    except OSError:
        return None
    if len(data) > EXECUTION_LIMIT:
        return None
    return data.decode('utf-8', errors='replace')


def chunk_sections(text):
    """(chunk id, body lines) for each '### C<n>' section; a section ends at the next heading of any level."""
    sections, current = [], None
    for line in text.splitlines():
        heading = CHUNK_HEADING.match(line)
        if heading:
            current = (heading.group(1), [])
            sections.append(current)
        elif MARKDOWN_HEADING.match(line):
            current = None
        elif current is not None:
            current[1].append(line)
    return sections


def mentions(text, session):
    return re.search(r'(?<![\w-])' + re.escape(session) + r'(?![\w-])', text) is not None


def field_values(lines, label):
    """Values of the `label: value` lines of a section, with list bullets removed."""
    values = []
    for line in lines:
        text = re.sub(r'^\s*[-*]\s*', '', line)
        if text.startswith(label + ':'):
            values.append(text[len(label) + 1:].strip())
    return values


def field_for(lines, label, session):
    """The value of a field when it is unambiguous for this session; None when missing or ambiguous."""
    values = field_values(lines, label)
    if len(values) == 1:
        return values[0] or None
    named = [v for v in values if mentions(v, session)]
    return named[0] if len(named) == 1 else None


def locate(sections, session):
    """The one chunk section that belongs to this delegate session, or None."""
    hits = [s for s in sections if mentions('\n'.join(s[1]), session)]
    if len(hits) > 1:
        hits = [s for s in hits if any(mentions(v, session) for v in field_values(s[1], 'Delegate session'))]
    return hits[0] if len(hits) == 1 else None


def names_model(text, observed):
    """Match full identities; a base-only kit claim may omit an observed variant.

    An explicit variant must match exactly, never fall back to the shared base.
    Boundaries also exclude longer model IDs and longer variant suffixes.
    """
    for model in observed:
        for candidate in {model, model.split('#')[0]}:
            if re.search(r'(?<![\w./#-])' + re.escape(candidate) + r'(?![\w/#-]|\.\w)', text):
                return True
    return False


def chunk_rows(report, messages, execution_md):
    """One row per runner-observed delegate session (a chunk attempt), in report['routing']['delegates'] order.

    The kit's claims come from execution.md and are compared with what the runner observed. Anything that
    cannot be parsed or located is None, never guessed; unknown cost is None, never zero.
    """
    routing = report.get('routing') if isinstance(report, dict) else None
    delegates = routing.get('delegates') if isinstance(routing, dict) else None
    if not isinstance(delegates, list):
        return []
    sections = chunk_sections(execution_md) if isinstance(execution_md, str) else []
    messages = messages if isinstance(messages, dict) else {}
    rows = []
    for entry in delegates:
        session = entry.get('session') if isinstance(entry, dict) else None
        if not isinstance(session, str):
            continue
        observed = [m for m in entry.get('models') or [] if isinstance(m, str)]
        tiers = [t for t in entry.get('tiers') or [] if isinstance(t, str)]
        section = locate(sections, session)
        chunk = tier = applied = requested = kit_observed = None
        flags = []
        if section is None:
            flags.append('session not found in execution.md')
        else:
            chunk, lines = section
            tier_text = field_for(lines, 'Model tier', session)
            if tier_text:
                match = TIER_WORD.search(tier_text)
                tier = match.group(1) if match else None
                if 'not applied' in tier_text:
                    applied = 'not applied'
                elif 'applied' in tier_text:
                    applied = 'applied'
            requested = field_for(lines, 'Requested model', session)
            kit_observed = field_for(lines, 'Observed model', session)
            if tier is None:
                flags.append('recommended tier not parsed')
        if observed:
            if tier is not None and applied == 'applied' and tier not in tiers:
                flags.append('kit says applied but observed model maps to tiers ' + (', '.join(tiers) or 'none'))
            if tier is not None and applied == 'not applied' and tier in tiers:
                flags.append('kit says not applied but observed model matches the tier')
            if requested is not None and not names_model(requested, observed):
                flags.append('kit requested model differs from observed')
            if kit_observed is not None and not names_model(kit_observed, observed):
                flags.append('kit observed model differs from observed')
        else:
            flags.append('no observed model')
        items = messages.get(session)
        calls = [m for m in items if isinstance(m, dict) and m.get('type') == 'assistant'] \
            if isinstance(items, list) else []
        rows.append({'session': session, 'chunk': chunk, 'recommended_tier': tier, 'kit_applied': applied,
                     'requested_model': requested, 'kit_observed_model': kit_observed,
                     'observed_models': observed, 'runner_tiers': tiers, 'steps': len(calls),
                     'input_tokens': known_sum(token(m, 'input') for m in calls),
                     'output_tokens': known_sum(token(m, 'output') for m in calls),
                     'cost': known_sum(m.get('cost') for m in calls), 'flags': flags})
    return rows


def chunk_table_rows(rows):
    def text(value):
        return 'n/a' if value is None else str(value)
    return [[text(r['chunk']), text(r['recommended_tier']), text(r['kit_applied']), text(r['requested_model']),
             text(r['kit_observed_model']), ', '.join(r['observed_models']) or 'n/a',
             ', '.join(r['runner_tiers']) or 'n/a', fmt(r['steps']), fmt(r['input_tokens']),
             fmt(r['output_tokens']), fmt(r['cost'], 4, '$'), '; '.join(r['flags'])] for r in rows]


CHUNK_RIGHT = (7, 8, 9, 10)


def chunk_text(rows):
    if not rows:
        return ['', 'Delegated chunks', 'none recorded']
    return ['', 'Delegated chunks', table(CHUNK_HEADERS, chunk_table_rows(rows), right=CHUNK_RIGHT)]


def chunk_html(rows):
    if not rows:
        return '<h2>Delegated chunks</h2><p>None recorded.</p>'
    return ('<h2>Delegated chunks</h2><div class="scroll">' +
            html_table(CHUNK_HEADERS, chunk_table_rows(rows), right=CHUNK_RIGHT) + '</div>'
            '<p class="note">Kit columns are read from execution.md; runner columns come from messages.json. '
            'n/a: not known.</p>')


TIER_ORDER = ('low-cost', 'standard', 'frontier')
TIER_HEADERS = ['tier', 'chunks', 'steps', 'input', 'output', 'cost', 'unknown cost rows']
TIER_RIGHT = (1, 2, 3, 4, 5, 6)
TIER_NOTE = 'per-tier costs do not add up to the delegate total (compaction or unattributed messages)'


def tier_order(name):
    """Low-cost, standard, frontier first; then combined keys sorted; then the unassigned groups last."""
    if name in TIER_ORDER:
        return (0, TIER_ORDER.index(name), name)
    if name in ('unmapped', 'not parsed'):
        return (2, 0, name)
    return (1, 0, name)


def cost_groups(rows, key_of):
    """Sum chunk rows per group. Unknown values stay None; a group with no known cost has cost None, not 0."""
    groups = {}
    for row in rows:
        groups.setdefault(key_of(row), []).append(row)
    out = []
    for name in sorted(groups, key=tier_order):
        items = groups[name]
        costs = [row.get('cost') for row in items]
        out.append({'tier': name, 'chunks': len(items),
                    'steps': sum(row.get('steps') or 0 for row in items),
                    'input_tokens': known_sum(row.get('input_tokens') for row in items),
                    'output_tokens': known_sum(row.get('output_tokens') for row in items),
                    'cost': known_sum(costs), 'cost_unknown_rows': sum(c is None for c in costs)})
    return out


def runner_tier_key(row):
    tiers = sorted({t for t in row.get('runner_tiers') or [] if isinstance(t, str) and t})
    return '+'.join(tiers) if tiers else 'unmapped'


def cost_by_tier(rows):
    """Cost split by the tier(s) of the model the runner observed, not the kit's recommendation."""
    return cost_groups(rows, runner_tier_key)


def cost_by_recommended_tier(rows):
    """Cost split by the kit's recorded tier; a recommendation that could not be parsed is 'not parsed'."""
    return cost_groups(rows, lambda row: row.get('recommended_tier') or 'not parsed')


def tier_cost_rows(groups):
    return [[g['tier'], fmt(g['chunks']), fmt(g['steps']), fmt(g['input_tokens']), fmt(g['output_tokens']),
             fmt(g['cost'], 4, '$'), fmt(g['cost_unknown_rows'])] for g in groups]


def cost_tier_view(report):
    rows = report.get('chunk_rows') or []
    by_tier = cost_by_tier(rows)
    delegate = (report.get('delegate_usage') or {}).get('observed_cost_usd')
    tier_total = known_sum(g['cost'] for g in by_tier)
    mismatch = valid_cost(tier_total) and valid_cost(delegate) and abs(tier_total - delegate) > 1e-9
    totals = [('delegate cost (delegate sessions)', delegate),
              ('workflow cost (workflow sessions)', (report.get('workflow_usage') or {}).get('observed_cost_usd')),
              ('responder cost (responder sessions)', (report.get('responder_usage') or {}).get('observed_cost_usd'))]
    return by_tier, cost_by_recommended_tier(rows), totals, mismatch


def cost_tier_text(report):
    by_tier, by_recommended, totals, mismatch = cost_tier_view(report)
    out = ['', 'Cost by tier']
    if not by_tier:
        out.append('none recorded')
    else:
        out += ['by runner-observed tier', table(TIER_HEADERS, tier_cost_rows(by_tier), right=TIER_RIGHT), '',
                'by recommended tier', table(TIER_HEADERS, tier_cost_rows(by_recommended), right=TIER_RIGHT)]
    out += [''] + [f'{label}: {fmt(value, 4, "$")}' for label, value in totals]
    if mismatch:
        out.append(TIER_NOTE)
    return out


def cost_tier_html(report):
    by_tier, by_recommended, totals, mismatch = cost_tier_view(report)
    parts = ['<h2>Cost by tier</h2>']
    if not by_tier:
        parts.append('<p>None recorded.</p>')
    else:
        parts.append('<h3>by runner-observed tier</h3><div class="scroll">' +
                     html_table(TIER_HEADERS, tier_cost_rows(by_tier), right=TIER_RIGHT) + '</div>')
        parts.append('<h3>by recommended tier</h3><div class="scroll">' +
                     html_table(TIER_HEADERS, tier_cost_rows(by_recommended), right=TIER_RIGHT) + '</div>')
    lines = [f'{label}: {fmt(value, 4, "$")}' for label, value in totals]
    parts.append('<ul>' + ''.join(f'<li>{html.escape(line)}</li>' for line in lines) + '</ul>')
    if mismatch:
        parts.append(f'<p class="note">{html.escape(TIER_NOTE)}</p>')
    return ''.join(parts)


def text_report(run, report, flow, phases):
    w = report.get('workflow_usage') or {}
    t = w.get('tokens') or {}
    out = [f'Run {run.name}: {report.get("outcome")}  backend={report.get("backend")}  '
           f'model={report.get("requested_model")}', f'elapsed {seconds(report.get("elapsed_seconds"))}, '
           f'{fmt(w.get("model_steps"))} steps, {fmt(w.get("tool_calls"))} tool calls '
           f'({fmt(w.get("tool_failures"))} failed), cost {fmt(w.get("observed_cost_usd"), 4, "$")}', '']
    evaluation = report.get('evaluation') or {}
    for name in ('baseline', 'acceptance'):
        item = evaluation.get(name) or {}
        out.append(f'{name}: ' + ('passed' if item.get('returncode') == 0 else 'FAILED' if item else 'not run'))
    out += ['', table(PHASE_HEADERS, phase_rows(phases), right=(1, 3, 4, 5, 6, 7, 8))]
    out += ['', 'tokens: ' + ', '.join(f'{k} {fmt(t.get(k))}' for k in TOKEN_KEYS)]
    notes = coverage_notes(report)
    if notes:
        out += ['', '* some calls were not measured; figures sum the measured calls only'] + ['  ' + n for n in notes]
    tools = tool_stats(flow)
    if tools:
        rows = [[n, c, f] for n, (c, f) in sorted(tools.items(), key=lambda kv: -kv[1][0])]
        out += ['', table(['tool', 'calls', 'failed'], rows, right=(1, 2))]
    calls = tool_calls(flow, phases)
    bad = [c for c in calls if c['outcome'] != 'ok']
    out += ['', f'Failed tool calls ({len(bad)})']
    out += [f'  [{c["phase"]}] {c["tool"]} {c["outcome"]}: {one_line(c["what"], 90)}\n      -> {one_line(c["reason"], 120)}'
            for c in bad]
    shell = [c for c in calls if c['tool'] == 'shell']
    out += ['', f'Shell commands run ({len(shell)}, in order)']
    out += [f'  {i:>3}. [{c["phase"]}] {c["outcome"]:<8} {one_line(c["what"], 140)}' for i, c in enumerate(shell, 1)]
    checks = consistency(report, flow, phases)
    out += ['', 'Consistency checks: ' + ('none failed' if not checks else str(len(checks)) + ' finding(s)')]
    out += ['  - ' + c for c in checks]
    if report.get('routing'):
        out += chunk_text(report.get('chunk_rows') or [])
        out += cost_tier_text(report)
    tracking = report.get('status_tracking') or {}
    for feature, info in tracking.items():
        models = info.get('models_by_phase') or {}
        out += ['', f'model recorded by the kit ({feature}): {info.get("usage_events", 0)} usage events']
        out += [f'  {phase}: {", ".join(names)}' for phase, names in models.items()]
    return '\n'.join(out)


def bar_chart(title, items, unit='', width=640):
    """Horizontal bars; items are (label, value or None)."""
    known = [v for _, v in items if v is not None]
    top = max(known) if known else 0
    row, left = 26, 110
    body = []
    for i, (label, value) in enumerate(items):
        y = 8 + i * row
        body.append(f'<text x="{left - 8}" y="{y + 15}" text-anchor="end">{html.escape(str(label))}</text>')
        if value is None:
            body.append(f'<text x="{left}" y="{y + 15}" class="muted">not measured</text>')
            continue
        length = (width - left - 90) * (value / top) if top else 0
        body.append(f'<rect x="{left}" y="{y}" width="{max(length, 1):.1f}" height="18" fill="{COLORS[0]}" rx="2"/>')
        body.append(f'<text x="{left + length + 6:.1f}" y="{y + 14}">{html.escape(unit.format(value))}</text>')
    return (f'<figure><figcaption>{html.escape(title)}</figcaption><svg viewBox="0 0 {width} {16 + row * len(items)}" '
            f'role="img" aria-label="{html.escape(title)}">{"".join(body)}</svg></figure>')


def stacked_chart(title, series, names, width=640):
    """Horizontal stacked bars; series is [(label, {name: value or None})]."""
    totals = [sum(v for v in d.values() if v) for _, d in series]
    top = max(totals) if totals and max(totals) else 1
    row, left = 26, 110
    body = []
    for i, (label, d) in enumerate(series):
        y = 8 + i * row
        body.append(f'<text x="{left - 8}" y="{y + 15}" text-anchor="end">{html.escape(label)}</text>')
        x = left
        for j, name in enumerate(names):
            v = d.get(name)
            if v:
                length = (width - left - 90) * v / top
                body.append(f'<rect x="{x:.1f}" y="{y}" width="{length:.1f}" height="18" fill="{COLORS[j]}">'
                            f'<title>{name}: {v:,}</title></rect>')
                x += length
        body.append(f'<text x="{x + 6:.1f}" y="{y + 14}">{totals[i]:,}</text>')
    legend = ''.join(f'<span><i style="background:{COLORS[j]}"></i>{n}</span>' for j, n in enumerate(names))
    return (f'<figure><figcaption>{html.escape(title)}</figcaption><div class="legend">{legend}</div>'
            f'<svg viewBox="0 0 {width} {16 + row * len(series)}" role="img" aria-label="{html.escape(title)}">'
            f'{"".join(body)}</svg></figure>')


def cumulative_chart(rows, width=640, height=200):
    """Cumulative reported cost by step, with phase boundaries. Skipped when no step has a cost."""
    if not any(valid(c) for _, c, _ in rows):
        return ''
    points, total = [], 0.0
    for _, cost, _ in rows:
        total += cost if valid(cost) else 0.0
        points.append(total)
    top = points[-1] or 1
    pad, w, h = 44, width - 60, height - 40
    xs = [pad + w * i / max(len(points) - 1, 1) for i in range(len(points))]
    ys = [10 + h * (1 - p / top) for p in points]
    path = ' '.join(f'{"M" if i == 0 else "L"}{x:.1f},{y:.1f}' for i, (x, y) in enumerate(zip(xs, ys)))
    marks, last = [], None
    for i, (label, _, _) in enumerate(rows):
        if label != last:
            marks.append(f'<line x1="{xs[i]:.1f}" x2="{xs[i]:.1f}" y1="10" y2="{10 + h}" class="grid"/>'
                         f'<text x="{xs[i] + 3:.1f}" y="{22 + (len(marks) % 2) * 12}" class="muted">{html.escape(label)}</text>')
            last = label
    return (f'<figure><figcaption>Cumulative reported cost by model step</figcaption>'
            f'<svg viewBox="0 0 {width} {height}" role="img" aria-label="Cumulative cost by step">{"".join(marks)}'
            f'<path d="{path}" fill="none" stroke="{COLORS[0]}" stroke-width="2"/>'
            f'<text x="{pad - 6}" y="{14}" text-anchor="end">${top:.3f}</text>'
            f'<text x="{pad - 6}" y="{10 + h}" text-anchor="end">$0</text>'
            f'<text x="{xs[-1]:.1f}" y="{h + 28}" text-anchor="end" class="muted">{len(points)} steps</text></svg></figure>')


def valid(value):
    return type(value) in (int, float) and value >= 0


def html_table(headers, rows, right=()):
    head = ''.join(f'<th{" class=r" if i in right else ""}>{html.escape(h)}</th>' for i, h in enumerate(headers))
    body = ''.join('<tr>' + ''.join(f'<td{" class=r" if i in right else ""}>{html.escape(str(c))}</td>'
                                    for i, c in enumerate(r)) + '</tr>' for r in rows)
    return f'<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>'


def html_code_table(headers, rows, code=()):
    head = ''.join(f'<th>{html.escape(h)}</th>' for h in headers)
    body = ''
    for row in rows:
        cells = ''.join(f'<td class="{"cmd" if i in code else ""}">' + (
            f'<code>{html.escape(str(c))}</code>' if i in code else html.escape(str(c))) + '</td>'
            for i, c in enumerate(row))
        flag = ' class="bad"' if len(row) > 2 and str(row[2]) not in ('ok',) and headers[2] == 'outcome' else ''
        body += f'<tr{flag}>{cells}</tr>'
    return f'<div class="scroll"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'


STYLE = """
:root{--bg:#fff;--fg:#1c1e21;--muted:#6b7280;--line:#e5e7eb;--ok:#15803d;--bad:#b91c1c}
@media(prefers-color-scheme:dark){:root{--bg:#14161a;--fg:#e6e8eb;--muted:#9aa3af;--line:#2a2e35;--ok:#4ade80;--bad:#f87171}}
body{background:var(--bg);color:var(--fg);font:15px/1.5 system-ui,sans-serif;max-width:860px;margin:0 auto;padding:24px 16px}
h1{font-size:1.4rem;margin:0}h2{font-size:1.1rem;margin:32px 0 8px}.muted,.sub{color:var(--muted)}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:12px;margin:16px 0}
.kpi{border:1px solid var(--line);border-radius:8px;padding:10px 12px}.kpi b{display:block;font-size:1.25rem}
.pass{color:var(--ok)}.fail{color:var(--bad)}
table{border-collapse:collapse;width:100%;font-size:.88rem}th,td{padding:5px 8px;border-bottom:1px solid var(--line);text-align:left}
.r{text-align:right;font-variant-numeric:tabular-nums}.scroll{overflow-x:auto}
figure{margin:12px 0}figcaption{font-weight:600;margin-bottom:4px}svg{width:100%;height:auto;fill:var(--fg);font-size:12px}
svg .muted{fill:var(--muted)}svg .grid{stroke:var(--line)}
.legend{display:flex;gap:14px;flex-wrap:wrap;font-size:.8rem;color:var(--muted)}
.legend i{display:inline-block;width:10px;height:10px;margin-right:5px;border-radius:2px}
.cmd{max-width:520px;word-break:break-all}code{font:12px ui-monospace,monospace}tr.bad td{background:rgba(185,28,28,.08)}
.note{border-left:3px solid var(--muted);padding:2px 12px;color:var(--muted);font-size:.88rem}
"""


def html_report(run, report, flow, phases):
    w = report.get('workflow_usage') or {}
    evaluation = report.get('evaluation') or {}
    ok = report.get('outcome') == 'passed'
    kpi = [('Outcome', f'<span class="{"pass" if ok else "fail"}">{html.escape(str(report.get("outcome")))}</span>'),
           ('Elapsed', seconds(report.get('elapsed_seconds'))), ('Model steps', fmt(w.get('model_steps'))),
           ('Tool calls', f'{fmt(w.get("tool_calls"))} ({fmt(w.get("tool_failures"))} failed)'),
           ('Reported cost', fmt(w.get('observed_cost_usd'), 4, '$'))]
    parts = [f'<h1>{html.escape(run.name)}</h1><p class="sub">{html.escape(str(report.get("backend")))} · '
             f'{html.escape(str(report.get("requested_model")))} · {html.escape(str(report.get("started_at")))}</p>',
             '<div class="kpis">' + ''.join(f'<div class="kpi">{k}<b>{v}</b></div>' for k, v in kpi) + '</div>']
    checks = [f'{n}: ' + ('passed' if (evaluation.get(n) or {}).get('returncode') == 0 else 'FAILED')
              for n in ('baseline', 'acceptance') if evaluation.get(n)]
    if checks:
        parts.append(f'<p>Independent checks — {html.escape("; ".join(checks))}</p>')
    parts += ['<h2>Phases</h2><div class="scroll">' + html_table(PHASE_HEADERS, phase_rows(phases),
                                                                right=(1, 3, 4, 5, 6, 7, 8)) + '</div>']
    notes = coverage_notes(report)
    if notes:
        parts.append('<p class="note">* Some calls were not measured; figures sum the measured calls only. ' +
                     html.escape(' | '.join(notes)) + '</p>')
    checks = consistency(report, flow, phases)
    parts.append('<h2>Consistency checks</h2>' + ('<p>All cross-checks agree.</p>' if not checks else
                 '<ul>' + ''.join(f'<li>{html.escape(c)}</li>' for c in checks) + '</ul>'))
    if report.get('routing'):
        parts.append(chunk_html(report.get('chunk_rows') or []))
        parts.append(cost_tier_html(report))
    labels = [p['phase'] for p in phases]
    parts.append('<h2>Charts</h2>')
    parts.append(bar_chart('Wall time per phase', [(p['phase'], p.get('elapsed_seconds')) for p in phases], '{:.0f}s'))
    parts.append(bar_chart('Model steps per phase', [(p['phase'], (p.get('workflow_usage') or {}).get('model_steps'))
                                                     for p in phases]))
    costs = [(p['phase'], (p.get('workflow_usage') or {}).get('observed_cost_usd')) for p in phases]
    if any(v is not None for _, v in costs):
        parts.append(bar_chart('Reported cost per phase', costs, '${:.4f}'))
    series = [(p['phase'], (p.get('workflow_usage') or {}).get('tokens') or {}) for p in phases]
    if any(v for _, d in series for v in d.values()):
        parts.append(stacked_chart('Tokens per phase (input, output, reasoning; cache excluded)',
                                   [(l, {k: d.get(k) for k in ('input', 'output', 'reasoning')}) for l, d in series],
                                   ['input', 'output', 'reasoning']))
        parts.append(bar_chart('Cache-read tokens per phase', [(l, d.get('cache_read')) for l, d in series], '{:,}'))
    rows = step_series(flow, phases)
    parts.append(cumulative_chart(rows))
    slow = [r[2] for r in rows if r[2] is not None]
    if slow:
        per_phase = {}
        for label, _, duration in rows:
            if duration is not None:
                per_phase.setdefault(label, []).append(duration)
        parts.append(bar_chart('Mean model step duration per phase',
                               [(l, sum(per_phase[l]) / len(per_phase[l]) if l in per_phase else None)
                                for l in labels], '{:.1f}s'))
    tools = tool_stats(flow)
    if tools:
        ordered = sorted(tools.items(), key=lambda kv: -kv[1][0])
        parts.append(bar_chart('Tool calls by tool', [(n, c) for n, (c, _) in ordered]))
        parts.append('<h2>Tools</h2>' + html_table(['tool', 'calls', 'failed'],
                                                   [[n, c, f] for n, (c, f) in ordered], right=(1, 2)))
    calls = tool_calls(flow, phases)
    bad = [c for c in calls if c['outcome'] != 'ok']
    shell = [c for c in calls if c['tool'] == 'shell']
    if calls:
        parts.append(f'<h2>Failed tool calls ({len(bad)})</h2>' + (
            html_code_table(['phase', 'tool', 'outcome', 'call', 'reason'],
                            [[c['phase'], c['tool'], c['outcome'], c['what'], one_line(c['reason'], 300)] for c in bad],
                            code=(3,)) if bad else '<p>None.</p>'))
        parts.append(f'<h2>Shell commands run ({len(shell)}, in order)</h2>' + html_code_table(
            ['#', 'phase', 'outcome', 'command'],
            [[i, c['phase'], c['outcome'], c['what']] for i, c in enumerate(shell, 1)], code=(3,)))
    tracking = report.get('status_tracking') or {}
    rows = [[feature, info.get('usage_events', 0), '; '.join(f'{p}: {", ".join(m)}' for p, m in
                                                           (info.get('models_by_phase') or {}).items()) or 'none recorded']
            for feature, info in tracking.items()]
    if rows:
        parts.append('<h2>Model recorded by the kit</h2>' + html_table(['feature', 'usage events', 'models'], rows) +
                     '<p class="note">From the skills\' own status.json usage events, to compare with the models '
                     'the runner observed per phase.</p>')
    if report.get('limitations'):
        parts.append('<h2>Limitations</h2><ul>' + ''.join(f'<li>{html.escape(str(x))}</li>'
                                                          for x in report['limitations']) + '</ul>')
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" '
            f'content="width=device-width,initial-scale=1"><title>{html.escape(run.name)} benchmark</title>'
            f'<style>{STYLE}</style></head><body>{"".join(parts)}</body></html>')


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('run', nargs='?', type=Path, help='run directory (default: newest under benchmarks/runs)')
    parser.add_argument('--no-html', action='store_true', help='print the text report only')
    parser.add_argument('--output', type=Path, help='HTML path (default: RUN/report.html)')
    args = parser.parse_args()
    run = args.run
    if run is None:
        candidates = sorted((p for p in RUNS.glob('run-*') if (p / 'report.json').exists()),
                            key=lambda p: p.stat().st_mtime)
        if not candidates:
            sys.exit('no finished runs under ' + str(RUNS))
        run = candidates[-1]
    report, flow, phases = collect(run)
    print(text_report(run, report, flow, phases))
    if not args.no_html:
        target = args.output or run / 'report.html'
        target.write_text(html_report(run, report, flow, phases))
        print(f'\nHTML report: {target}')


if __name__ == '__main__':
    main()
