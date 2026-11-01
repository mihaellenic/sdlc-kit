# Status tracking helper

`status_tracking.py` (this directory) validates and persists the version 1 `status.json` record defined in [artifacts.md](../../../contracts/artifacts.md) under the write permission in [lifecycle.md](../../../contracts/lifecycle.md). It is standard-library Python, runs only when explicitly invoked, and never selects a feature, starts a background process, or installs anything.

## What it does not certify

Snapshots and events are caller-supplied facts. The helper checks shape, identity, and consistency of those facts; it does not read artifacts, git state, clocks, or telemetry, and it does not certify canonical evidence, approval, completion, or verification. Canonical artifacts still win under State precedence.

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

## Python API

`read_status(feature_dir, feature_id)` returns `{"result": "valid"|"absent", "record": ...}`. `write_status(feature_dir, feature_id, init_snapshot=None, new_event=None)` returns `{"result": "created"|"updated"|"unchanged", ...}`. Both raise `TrackingError`.

## Refusals and safety

Refused without overwrite or repair: malformed JSON, duplicate keys, nonfinite numbers, unknown fields, unsupported version, inconsistent statistics, feature identity mismatch, a symlink or non-regular `status.json`, and symlinked directory components. A new record is serialized to a uniquely named temporary sibling (`.status.json.<random>.tmp`), flushed, and renamed over the target. On any serialization, write, or rename failure the previous bytes stay in place and only the temporary file created by that call is removed.

If the platform lacks no-follow, directory-relative file operations, the helper raises `TrackingError` ("tracking unavailable"); there is no fallback. Report tracking as unavailable rather than claiming a write.

## Limits

Single writer per feature; concurrent writers are unsupported. Atomic rename and fsync are best effort, with no crash-durability guarantee. Rejected records need separately authorized recovery. Tests use isolated fixtures, which are helper evidence, not real agent lifecycle evidence.
