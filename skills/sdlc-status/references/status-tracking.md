# Status tracking helper

`status_tracking.py` (this directory) validates and persists the version 1 `status.json` record defined in [artifacts.md](../../../contracts/artifacts.md) under the write permission in [lifecycle.md](../../../contracts/lifecycle.md). It is standard-library Python, runs only when explicitly invoked, and never selects a feature, starts a background process, or installs anything.

## What it does not certify

Snapshots and events are caller-supplied facts. The helper checks shape, identity, and consistency of those facts; it does not read artifacts, git state, clocks, or telemetry, and it does not certify canonical evidence, approval, completion, or verification. Canonical artifacts still win under State precedence.

## Automatic phase recording

Define, assess, strategize, execute, and verify automatically maintain the selected feature's record; this is not an opt-in step. Follow the [record contract](../../../contracts/artifacts.md#feature-status-tracking) and [bounded write permission](../../../contracts/lifecycle.md#tracking-write-exception).

1. Select the feature unambiguously and find its directory without mutation. Record run start before phase work; define starts after selecting its directory. Initialize missing tracking prospectively, never reconstructing history.
2. Read each boundary clock at that moment; never estimate, round, or backfill timestamps. Missing clocks and telemetry stay unknown with reasons. Record snapshots when canonical facts change and at phase end.
3. Execute records attempt start and end at actual gate-attempt boundaries. A retry is a new attempt; a resume of the same observation reuses IDs. Link evidence in `execution.md` by reference: tracking is not evidence. Baseline and verification checks are not gate attempts.
4. Record the model and exposed usage per run, or per attempt for execute, using Recording the model below. Record actual model/usage only when the harness exposes it; requested or assumed models are not observations.
5. Record run end when control permits, including drafts, blocked/failed results, and early exits. A start is not completion; a draft is not `defined`. A hard-interrupted run stays open: never fabricate an end. Only verify records a non-null phase validation outcome.
6. If the writer is denied, unavailable, or not usable before feature selection, report “tracking unavailable” and continue permitted canonical work. Never claim persistence, bypass denial, install tooling, or use unsafe writes. Tracking never satisfies a gate or upgrades state. Status remains read-only, even when a report file is requested.

## Command line

Run from any directory; quote paths with spaces. Use `-I -B` so no bytecode or local imports are involved.

```
python3 -I -B status_tracking.py read  FEATURE_DIR --feature-id ID
python3 -I -B status_tracking.py write FEATURE_DIR --feature-id ID [--snapshot FILE|-] [--event FILE|-]
```

- `FEATURE_DIR` is the explicitly selected feature directory (default `.sdlc/<feature>` or a relocated one). The only target is `FEATURE_DIR/status.json`. Paths containing `..` are refused, and so is any symlinked component. The directory must already exist; it is never created.
- `--snapshot` is a JSON snapshot object, used only when `status.json` is absent (prospective initialization, no inferred history). It is ignored if a record exists. `--event` is one event object per the Event protocol. At most one input may be `-` (stdin).
- Output is JSON on stdout. `write` reports `created`, `updated`, or `unchanged`. An exact replay of a stored event is `unchanged` and writes nothing; a conflicting event ID is rejected.
- `read` is read-only: it creates no files, directories, or bytecode, and never initializes. A missing file or directory reports `absent` (tracking not initialized), exit 0.
- Exit 2 with `error:` on stderr for any refusal; nothing is changed.

## Boundary clocks and phase outcomes

Each boundary `clock.timestamp` is read from the clock at that moment, immediately before the event is written (for example `date -u +%Y-%m-%dT%H:%M:%SZ`); it is never estimated, rounded, extrapolated, copied from an earlier reading, or backfilled. If no clock reading was taken at the boundary, record the timestamp as unknown with its reason: a null elapsed is correct, an invented one is not. An end is not pre-recorded: record it only after the phase work ends.

`define`, `assess`, `strategize` and `execute` runs record `validation_outcome` null: execution command results are linked as evidence references and support `implemented`, not `verified`. Only a verify run may record a non-null phase `validation_outcome`.

## Recording the model

Each run records which model did its work, so status and history can answer "which model ran which step". Append one `usage` event (see [usage provenance](../../../contracts/artifacts.md#usage-provenance-and-overlap)) just before the run's `phase_end`; `execute` instead records one attempt-scoped event per attempt (`attempt_id` and `chunk_id` set, `scope_kind` `attempt`), because run and attempt scopes in one run are alternatives, not additive.

- `actual_model_id` is the exact ID the harness exposes to this session (for example the model line in its runtime context), copied verbatim. If none is exposed, record `value` null with a reason. Never use your own belief about what you are or a model you merely requested; a delegate's ID comes only from the delegate session's completed messages.
- Tokens, cost and currency are usually not visible to the session: record each as null with a reason such as "not exposed to the session". Never estimate.
- `source` names the harness and method (for example `opencode runtime context`), `scope_id` is the run or attempt ID, `overlaps_with` is `[]`, and `disjoint` is `false` unless disjointness was observed.

```
{"event_id": "<feature>-<phase>-usage-<stamp>", "type": "usage", "phase": "<phase>", "run_id": "<run>",
 "attempt_id": null, "chunk_id": null, "observed_at": {"value": "<UTC now>", "reason": null},
 "payload": {"source": "<harness> runtime context", "scope_id": "<run>", "scope_kind": "run",
  "overlaps_with": [], "disjoint": false,
  "actual_model_id": {"value": "<provider/model>", "reason": null},
  "input_tokens": {"value": null, "reason": "not exposed to the session"},
  "output_tokens": {"value": null, "reason": "not exposed to the session"},
  "cost": {"value": null, "reason": "not exposed to the session"},
  "currency": {"value": null, "reason": "not exposed to the session"}}}
```

A failed or denied usage write is reported as tracking unavailable and never blocks the phase. A model-only event leaves the aggregate token and cost totals unknown with a reason; that is expected.

## Python API

`read_status(feature_dir, feature_id)` returns `{"result": "valid"|"absent", "record": ...}`. `write_status(feature_dir, feature_id, init_snapshot=None, new_event=None)` returns `{"result": "created"|"updated"|"unchanged", ...}`. Both raise `TrackingError`.

## A denied command is not an unavailable shell

A harness may allow only some commands. An unrelated command denial does not establish that permitted helper or clock operations are unavailable. Respect the denied action: never rephrase it or switch tools to bypass the denial. Use separately permitted tracking operations only within their own permission scope; otherwise report tracking unavailable.

## Refusals and safety

Refused without overwrite or repair: malformed JSON, duplicate keys, nonfinite numbers, unknown fields, unsupported version, inconsistent statistics, feature identity mismatch, a symlink or non-regular `status.json`, and symlinked directory components. A new record is serialized to a uniquely named temporary sibling (`.status.json.<random>.tmp`), flushed, and renamed over the target. On any serialization, write, or rename failure the previous bytes stay in place and only the temporary file created by that call is removed.

If the platform lacks no-follow, directory-relative file operations, the helper raises `TrackingError` ("tracking unavailable"); there is no fallback. Report tracking as unavailable rather than claiming a write.

## Limits

Single writer per feature; concurrent writers are unsupported. Atomic rename and fsync are best effort, with no crash-durability guarantee. Rejected records need separately authorized recovery. Tests use isolated fixtures, which are helper evidence, not real agent lifecycle evidence.
