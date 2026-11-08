# Local SDLC benchmark — OpenCode or Claude Code

Runs the SDLC kit against a fresh copy of a tiny Python task API. No Docker or
packages. Two backends, chosen with `--backend` (default `opencode`):

| | `opencode` | `claude` |
|---|---|---|
| Auth | `--use-opencode-auth` (your stored API key + provider config) or `--credential-env` | your Claude Code subscription login, automatically |
| State | private HOME/XDG, loopback server | **your real HOME**, settings, memory, hooks; only the workspace is fresh |
| Model | `provider/model[#variant]` | alias or ID: `sonnet`, `claude-sonnet-5-5` |

Requires Python 3.10+, Git, and OpenCode V2 (tested with **2.2.5**) and/or Claude
Code (tested with **2.1.308**) on macOS.

## Start without model calls

From the kit root:

```sh
python3 benchmarks/runner.py preflight --model openai/example
```

The placeholder model is sufficient for preflight: it never submits a model
prompt or requires provider credentials. It checks private paths, config sources,
exact skill discovery, session/message access, and a question-form reply round-trip.
Preflight waits up to 10 seconds for asynchronous skill discovery; unexpected or
duplicate filesystem skills and paths outside the pinned bundle are rejected immediately.
OpenCode may briefly return built-in skills before applying the profile; preflight
waits for those to disappear and requires exactly the six pinned skills before proceeding.
It also runs the fixture baseline and proves the requested feature is not already
implemented. Feature acceptance failures **before** execution are expected.

Each invocation prints its unique output directory under
`benchmarks/runs/`. Failed prepared runs retain their reports.
Failures before preparation (for example a missing executable) print an error.
Runs are never reused or automatically deleted.

## Use your own OpenCode providers and auth

```sh
python3 benchmarks/runner.py run --use-opencode-auth --allow-paid \
  --model ollama-cloud/deepseek-v4.1-flash
```

OpenCode V2 keeps credentials in its own database, so this mode points the private
server's `XDG_DATA_HOME` at **your real OpenCode data directory** (found with
`opencode debug paths`). OpenCode reads your stored logins itself; the runner never reads,
copies or logs a credential, and OAuth logins work natively. Config stays private and
pinned (profile, copied kit skills, no project config, MCP or plugins), and the model
provider's definition from your `opencode.jsonc` is copied into that private config.

Trade-offs: benchmark sessions are written to your real `opencode.db` and show up in your
session history, and the data-dir isolation check is relaxed for exactly `data`, `db`,
`log` and `repos`. Provider configs that read secrets via `{env:}`/`{file:}` are refused
(not inherited). Preflight accepts the flag too and proves the provider config resolves
without a model call; it cannot prove the credential is valid, only the first model turn does.

## Run against your Claude Code subscription

```sh
python3 benchmarks/runner.py preflight --backend claude --model sonnet   # no model call
python3 benchmarks/runner.py run --backend claude --model sonnet --allow-paid
```

Uses `claude -p` with your existing login; it consumes subscription limits, not API
billing. `ANTHROPIC_API_KEY` is removed from the child environment and a turn is refused
unless Claude Code reports `apiKeySource: none`. The kit under test is copied to
`workspace/.claude/{skills,contracts,adapters}`. Tools are limited to read/edit/search/
skill and the same narrow shell allowlist as OpenCode (see `SHELL_ALLOWED` in `runner.py`); subagents, web and MCP are off.
Print mode has no question tool, so clarifications go through the chat-answer path
(the no-tools responder). Denied tool attempts are counted as `permission_denials`
rather than blocking the run.

**Shadowing guard:** personal skills outrank project skills, so if `~/.claude/skills/sdlc-*`
(or `~/.claude/contracts`, `adapters`) exist and differ from the working tree, preflight
refuses instead of silently benchmarking the installed copy. Update or remove it first.

Cost for this backend is the API list-price equivalent of the usage; `--max-cost-usd` is
enforced both by polling and by `--max-budget-usd` on each turn. Tokens and cost come
from per-turn result events; thinking tokens are counted inside output.

## Run a paid scenario explicitly

Set `BENCHMARK_MODEL` to an exact model ID available from your provider and
populate `OPENAI_API_KEY` in your shell. Do not put credentials in scenario files.

```sh
python3 benchmarks/runner.py run \
  --model "$BENCHMARK_MODEL" \
  --credential-env OPENAI_API_KEY \
  --allow-paid \
  --timeout 600 --max-steps 250 --max-clarifications 10 --max-cost-usd 2
```

Anthropic is also supported through `--credential-env ANTHROPIC_API_KEY` and an
`anthropic/...` model. For any provider you have already logged in to, use `--use-opencode-auth`. The selected credential is passed only into the
private OpenCode environment; the independent evaluator receives no provider key.
Agent shell commands still inherit the private server's environment and can see
that selected key: **do not run untrusted scenarios**.

Optional flags:

- `--responder-model provider/model`: separate clarification model, same provider
  as the workflow; defaults to the explicitly selected workflow model.
- `--output PATH`: fresh run directories below this path.
- `--opencode PATH`: select a particular installed executable.

No paid model run was performed while developing this slice. Preflight success
does not establish that your chosen provider/model or the complete agent workflow
works. The first paid run is also the end-to-end model integration check.

## Scenario and control flow

The current kit leaves model choice and delegation to the harness. The runner's
`--routing` mode, tier reports, and scripted execution-mode answers are retained
for historical experiments; they are not requirements of the current workflow.
Use the default non-routing mode to evaluate the simplified kit.

`scenarios/filtering.json` supplies the request, facts and scope. The app exposes
an in-process `TaskAPI.dispatch`, not a running HTTP service. The feature adds
`GET /tasks?status=open|done`; production code stays in `task_api.py` for this slice.

The controller explicitly invokes define → assess → strategize → execute → verify
→ status, using the **copied current on-disk kit**, not your personal installed
skills. Definition and strategy approvals are limited to the scenario facts;
they never authorize waived checks, commits, installation or publishing.

Expected execution-mode questions receive a scripted inline answer unless `--routing`
is used (then a scripted delegated answer; see Tier routing below). Other forms
or chat-only questions go to a separate no-tools scenario-user session, which
gets only scenario facts and the question. Answers, including AI answers, are
logged. Missing facts, invalid replies, unsupported conditional forms, unexpected
permission requests and limit exhaustion block the run; nothing silently invents
requirements or grants extra permissions. AI replies are not deterministic;
the transcript identifies this source of variation. Answer replay is future work.

The minimal profile denies subagents, web tools, external-directory tools, plugins,
MCP and integration connections. Shell uses a narrow allowlist: tests, the tracking helper, `date`, read-only git inspection, hashing and output filters.
Model routing and delegation are not part of the minimal profile; they are in the
separate `--routing` profile described in the next section.

## Tier routing (delegated chunks)

The kit records a recommended model tier (`low-cost`, `standard` or `frontier`) for each
execute chunk. `--routing` runs those chunks as delegates, each on the model mapped to its
tier, so the cost and behavior of each tier can be measured. OpenCode backend only.

```sh
python3 benchmarks/runner.py run --use-opencode-auth --allow-paid \
  --model ollama-cloud/glm-5.3 --scenario priority-export --routing \
  --tier-model frontier=ollama-cloud/glm-5.3 standard=ollama-cloud/glm-5.3-flash \
  low-cost=ollama-cloud/deepseek-v4.1-flash
```

A real run needs `--allow-paid` and exactly one of `--credential-env` or
`--use-opencode-auth`, as above. `preflight` accepts the same options and checks the
mapping without a model call.

### What it is

- `--routing` and `--tier-model` must be given together. `--tier-model` takes all three
  tiers, each as `TIER=MODEL`: `low-cost=…`, `standard=…` and `frontier=…`. Missing,
  duplicate or unknown tiers are refused.
- Each model must be an explicit `provider/model[#variant]` that `opencode models` lists.
  An unlisted model is refused before the run starts.
- In this slice all three models must use the same provider as `--model`.
- `--model` stays the session model for the whole workflow.

### What the kit can and cannot do

- A tier is only a recommendation, written by the kit into `execution.md`. The benchmark
  cannot choose which chunk gets which tier, so the tier spread of a run is up to the kit.
- Only execute chunks can run on another model. Define, assess, strategize, verify and
  status always run on `--model`. The execute phase's own controller session also stays
  on `--model`; only the delegated chunk sessions use the mapped models.
- The report compares what the kit recorded with what the runner observed (see
  Reporting below). It does not make the kit's recommendation correct.

### What changes in the profile

The routing profile differs from the minimal profile in these ways only:

- The sub-agent tool is allowed and a `delegate` agent is defined (both unverified, see
  below). The minimal profile still denies sub-agents.
- The worker prompt says to delegate only execute chunks, one at a time, and only on the
  approved mapped models.
- The execution-mode question is answered "delegated". The mapping question is approved
  with exactly the tier-to-model mapping, including explicit variants and each model's
  assigned tier. Scripted replies accept only bounded question wording and exact option
  labels/values; extra instructions, swapped tiers, changed variants and bundled permissions
  are not scripted. No fallback to the default model, commit, install or publish is approved.
- Any other form or chat question goes to the scenario responder, which sees only the
  scenario facts. If the facts do not answer it, the run is blocked.

The minimal profile (no `--routing`) is unchanged: sub-agents are denied and
execution-mode questions are answered inline.

### Failure rule

- If a delegate session uses a model outside the mapping, the run stops with the reason
  `delegate used an unmapped model: <model>`. The report outcome stays `blocked`, not
  `passed`. A mapping with `#variant` accepts only that variant; one without accepts any.
- Delegate messages count toward `--max-steps` and `--max-cost-usd`, like workflow and
  responder messages.

### Reporting

`report.json` gains:

- `delegate_usage`: totals for delegate sessions only. Without `--routing` it is empty.
- `routing` (routing runs only): `tier_models`, and one `delegates` entry per delegate
  session with `session`, `parent`, `models` and `tiers`.
- `delegate_usage` for each phase in `phases.json` and `report.json` `phases`.

Delegate usage is kept separate from `workflow_usage` and `responder_usage`; it is never
added into them.

For routing runs, `python3 benchmarks/report.py RUN` also prints:

- **Delegated chunks**: one row per delegate session, with chunk, kit tier, kit applied,
  kit requested model, kit observed model, runner observed model, runner tier, steps,
  input and output tokens, cost and flags. A chunk is found by the delegate session ID
  appearing in its `execution.md` section; if no single section matches, the chunk is
  `n/a` and the row is flagged. A flag marks a disagreement: the kit says applied and the
  observed model does not map to its recommended tier, or the kit says not applied and it
  does; the kit's requested or observed model differs from the runner's (including conflicting
  explicit variants; a base-only kit claim may omit an observed variant); the tier could
  not be read; or there is no observed model. Unknown values show `n/a`, never zero.
- **Cost by tier**: cost by the runner-observed tier and by the kit's recommended tier
  (`not parsed` when unreadable), each with chunk count, steps, tokens, cost and the
  number of rows with unknown cost. Below them are separate delegate, workflow and
  responder totals. A note appears if the per-tier costs do not add up to the delegate
  total.

### Scenarios

- `--scenario NAME` loads `benchmarks/scenarios/NAME.json`; the default is `filtering`.
  Unknown names are refused.
- `priority-export` is the larger scenario. It adds task priorities, sorting and
  `min_priority` filtering, `PATCH /tasks/<id>` updates and CSV export with
  formula-injection protection. It is meant to give several separately checkable chunks,
  so more than one tier can be recommended.
- It runs on the same fixture as `filtering` (`benchmarks/fixture`). Its trusted
  acceptance tests are in `benchmarks/acceptance_priority.py`, evaluated the same way as
  the filtering acceptance tests.
- A reference solution lives only in `tests/reference/`. The test suite uses it; a run
  never copies it.

### Known unverified

- The session listing (`GET /api/session` with `id` and `parentID`) used to find delegates
  has not been observed on a real OpenCode server.
- The `subagent:*` policy resource form and the `delegate` agent shape are unverified.
- Whether delegates inherit the policies (edit denial, shell allowlist) is unproven.
- The kit's real execution-mode and mapping form shapes are unseen. The mapping answer is
  a text match and may need changing after a real run.
- How many tiers a real run recommends is known only after a real run.
- Whether delegate tokens and cost are exposed on delegate messages is unknown; unknown
  cost shows `n/a`.
- No paid routing run has been performed.

## Output and metrics

- `report.json`: outcome, limits, timestamps, elapsed wall time, phase durations,
  independent baseline/acceptance results, workflow and responder usage separately.
- `phases.json` / `report.json` `phases`: per phase, elapsed time, gate result and separate
  `workflow_usage` / `responder_usage` (models, steps, tokens, cost) for just that phase's messages.
- `report.json` `status_tracking`: the `actual_model_id` the kit's own `status.json` `usage`
  events claim per phase (empty if the skills recorded none), to compare with the observed models.
- `messages.json`, `prompts.json`, `answers.json`, `phases.json`: inspectable trace.
- `final.diff`: added, changed and deleted source/test/docs files; workflow artifacts
  remain under `workspace/.sdlc/<scenario id>/` (for example `task-filtering` for
  `filtering`, `task-priority-export` for `priority-export`).
- `inputs.json`: bundle/fixture/scenario hashes and runner hash, including dirty kit
  contents. `config/opencode/opencode.json` pins the profile and requested model.
- `server.log` and private OpenCode data/logs: startup/runtime diagnostics.
- `workspace/`: preserved final app, tests and workflow artifacts.

“Steps” means distinct assistant/model-step messages (default limit 250; a full run takes
roughly 100+), **not** phases or tool calls. The runner's own interrupt-abort message is not counted.
Tool calls, tool failures, retry-bearing messages and compactions are counted separately. Observed
model IDs come from assistant messages and are checked against requested IDs.
Usage includes assistant and exposed compaction messages, deduplicated by message ID.
Automatic compaction is disabled in the minimal profile. Token categories (input, output, reasoning,
cache read/write) stay separate; no invented combined token total. Absent/partial
usage is `null` with a coverage explanation, never an assumed zero. Cost means the
API's reported USD cost, not a verified invoice. Responder usage is separate.

Timeout applies to workflow execution, including clarification waits; startup and
independent checks have their own timeouts. The total elapsed measurement includes
those stages. Step and cost limits are polled, so an in-flight call can overshoot.
A completed step without cost telemetry blocks paid execution because its budget
cannot be monitored. Interrupted/crashed processes may leave incomplete evidence;
inspect the retained directory rather than treating it as a success.

“Passed” means the controller completed all six phase turns, all five artifacts
have a complete-status marker, and controller-owned baseline and acceptance tests
passed. Artifact gates are **structural**, not semantic grading of SDLC quality.
The evaluator runs trusted tests outside the editable fixture against a copy of
`task_api.py`; changing fixture tests cannot make acceptance pass. Further
validation scenarios, semantic workflow rubrics, comparisons and dashboards
are deferred.

## Isolation is not a security sandbox

Each run gets private HOME, XDG config/data/cache/state, temporary directory,
database and loopback server. Project configuration discovery is explicitly
disabled; the global private config names only the copied workflow skills.
Observed config sources/skills must match this profile. Populated system config
or managed OpenCode preferences are refused, not overridden. Personal service and
configuration are never modified.

Agent-generated Python/tests execute with your OS user authority. Permission
policies, directory boundaries and source-only evaluator copying do **not** stop
hostile code from reading files, accessing the network or tampering with evidence.
Run directories are mode 0700 but are not isolated from processes owned by you.
Logs/traces may contain scenario/source data; review and redact before sharing.
Process cleanup is best effort, not a guarantee against detached child processes.

## Development checks

```sh
python3 -m unittest discover -s tests -p test_benchmark.py
python3 -m unittest discover -s tests
python3 scripts/validate_kit.py
BENCHMARK_LIVE=1 python3 -m unittest tests.test_benchmark.ClaudeLiveSmokeTests  # ~2 haiku turns
```

Unit/protocol-double tests (including a fake `claude` executable) use no providers. A real no-model preflight is manual,
so the ordinary suite does not require an installed OpenCode binary or network.

Authoritative interfaces consulted: [CLI](https://opencode.ai/v2/docs/cli),
[config](https://opencode.ai/v2/docs/config),
[instructions](https://opencode.ai/v2/docs/instructions),
[policies](https://opencode.ai/v2/docs/policies),
[permissions](https://opencode.ai/v2/docs/permissions),
[API](https://opencode.ai/v2/docs/api),
[troubleshooting](https://opencode.ai/v2/docs/troubleshooting).
