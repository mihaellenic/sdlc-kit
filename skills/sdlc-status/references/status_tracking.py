"""Schema-1 status records; pure functions, standard library only.

create_record(feature_id, snapshot) initializes prospective history.
apply_event(record, event) returns a detached updated record (exact replay is a
no-op). validate_record(record) returns None, or raises ValueError. None of these
functions certify canonical evidence, discover inputs, read clocks, or do I/O.

read_status(feature_dir, feature_id) never writes. write_status(feature_dir,
feature_id, init_snapshot, new_event) persists only feature_dir/status.json through
a unique owned temporary sibling and best-effort atomic replacement (single writer).
Both need directory-relative, no-follow file operations, else TrackingError says
tracking is unavailable. See status-tracking.md for the command line.
"""

from copy import deepcopy
from datetime import datetime
from decimal import Decimal, localcontext
import argparse
import json
import math
import os
import re
import secrets
import stat
import sys


PHASES = ("define", "assess", "strategize", "execute", "verify")
STATES = ("defined", "assessed", "planned", "executing", "implemented", "verified", "blocked")
OUTCOMES = ("verified", "failed", "blocked", "unverified")
ARTIFACTS = ("definition.md", "assessment.md", "strategy.md", "execution.md", "verification.md")
USAGE_FIELDS = ("actual_model_id", "input_tokens", "output_tokens", "cost", "currency")


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _object(value, keys):
    _require(type(value) is dict and set(value) == set(keys.split()),
             "object must have exactly: " + keys)


def _text(value):
    _require(type(value) is str and bool(value.strip()), "expected nonempty string")


def _enum(value, choices, nullable=False):
    _require((nullable and value is None) or (type(value) is str and value in choices),
             "invalid enum value")


def _integer(value):
    _require(type(value) is int and value >= 0, "expected nonnegative integer")


def _number(value):
    _require(type(value) in (int, float) and value >= 0 and
             (type(value) is int or math.isfinite(value)), "expected finite nonnegative number")


def _boolean(value):
    _require(type(value) is bool, "expected boolean")


def _timestamp(value):
    _text(value)
    _require(re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?Z", value),
             "expected RFC 3339 UTC timestamp with Z")
    try:
        return datetime.fromisoformat(value[:-1] + "+00:00")
    except ValueError as exc:
        raise ValueError("invalid UTC timestamp") from exc


def _observation(value, check):
    _object(value, "value reason")
    if value["value"] is None:
        _text(value["reason"])
    else:
        _require(value["reason"] is None, "known value must have null reason")
        check(value["value"])


def _list(value, check):
    _require(type(value) is list, "expected list")
    for item in value:
        check(item)


def _reference(value):
    _text(value)
    path = value.split("#", 1)[0]
    _require(path and not path.startswith("/") and "\\" not in path and
             ":" not in path and all(p not in ("", ".", "..") for p in path.split("/")),
             "expected feature-relative reference")


def _snapshot(value):
    _object(value, "observed_at context currency currency_reason workflow_state state_reason current_phase phases blockers next_action")
    _observation(value["observed_at"], _timestamp)
    context = value["context"]
    _object(context, "revision dirty input_fingerprint dependency_scope artifacts")
    for key in ("revision", "input_fingerprint"):
        _observation(context[key], _text)
    _observation(context["dirty"], _boolean)
    _list(context["dependency_scope"], _text)
    _require(type(context["artifacts"]) is list, "expected artifacts list")
    paths = set()
    for artifact in context["artifacts"]:
        _object(artifact, "path version status")
        _enum(artifact["path"], ARTIFACTS)
        _require(artifact["path"] not in paths, "duplicate artifact")
        paths.add(artifact["path"])
        _integer(artifact["version"])
        _require(artifact["version"] > 0, "artifact version must be positive")
        _enum(artifact["status"], ("draft", "complete"))
    _enum(value["currency"], ("current", "stale", "unknown"))
    _enum(value["workflow_state"], STATES, nullable=True)
    _enum(value["current_phase"], PHASES, nullable=True)
    for key in ("currency_reason", "state_reason", "next_action"):
        _text(value[key])
    _require(type(value["phases"]) is dict and set(value["phases"]) == set(PHASES),
             "expected exactly five recording phases")
    for phase in value["phases"].values():
        _object(phase, "completion skip validation_outcome")
        _enum(phase["completion"], ("not_started", "draft", "complete"))
        _enum(phase["validation_outcome"], OUTCOMES, nullable=True)
        if phase["skip"] is not None:
            _object(phase["skip"], "reason source_ref")
            _text(phase["skip"]["reason"])
            _reference(phase["skip"]["source_ref"])
            _require(phase["completion"] == "not_started", "skip is not completion")
    _require(type(value["blockers"]) is list, "expected blockers list")
    ids = set()
    for blocker in value["blockers"]:
        _object(blocker, "id reason source_ref")
        _text(blocker["id"])
        _text(blocker["reason"])
        _reference(blocker["source_ref"])
        _require(blocker["id"] not in ids, "duplicate blocker ID")
        ids.add(blocker["id"])


def _clock(value):
    _object(value, "timestamp clock_id")
    _observation(value["timestamp"], _timestamp)
    if value["timestamp"]["value"] is None:
        _require(value["clock_id"] is None, "unknown clock must have null ID")
    else:
        _text(value["clock_id"])


def _usage(value):
    _object(value, "source scope_id scope_kind overlaps_with disjoint actual_model_id input_tokens output_tokens cost currency")
    _text(value["source"])
    _text(value["scope_id"])
    _enum(value["scope_kind"], ("run", "attempt", "session", "delegate"))
    _list(value["overlaps_with"], _text)
    _require(len(set(value["overlaps_with"])) == len(value["overlaps_with"]) and
             value["scope_id"] not in value["overlaps_with"], "invalid overlap IDs")
    _boolean(value["disjoint"])
    for key in USAGE_FIELDS:
        check = _integer if key.endswith("tokens") else _number if key == "cost" else _text
        _observation(value[key], check)
    _require(value["actual_model_id"]["value"] not in ("low-cost", "standard", "frontier"),
             "recommended tier is not an actual model ID")
    _require(value["cost"]["value"] is None or value["currency"]["value"] is not None,
             "known cost requires observed currency")


def _event(value):
    _object(value, "event_id type phase run_id attempt_id chunk_id observed_at payload")
    for key in ("event_id", "run_id"):
        _text(value[key])
    _enum(value["phase"], PHASES)
    _observation(value["observed_at"], _timestamp)
    kind = value["type"]
    _enum(kind, ("phase_start", "phase_end", "attempt_start", "attempt_end", "snapshot", "usage"))
    attempt = kind.startswith("attempt_") or (kind == "usage" and value["attempt_id"] is not None)
    if attempt:
        _text(value["attempt_id"])
        _text(value["chunk_id"])
        _require(value["phase"] == "execute", "attempts are execute only")
    else:
        _require(value["attempt_id"] is None and value["chunk_id"] is None,
                 "unexpected attempt/chunk reference")
    payload = value["payload"]
    if kind.endswith("_start"):
        _object(payload, "clock")
        _clock(payload["clock"])
    elif kind.endswith("_end"):
        if kind == "phase_end":
            _object(payload, "clock completion validation_outcome reason evidence_refs")
            _enum(payload["completion"], ("draft", "complete", "incomplete"))
            _enum(payload["validation_outcome"], OUTCOMES, nullable=True)
        else:
            _object(payload, "clock gate_result reason evidence_refs")
            _enum(payload["gate_result"], ("passed", "failed", "blocked", "unrun"))
            _require(payload["gate_result"] not in ("passed", "failed") or
                     bool(payload["evidence_refs"]), "pass/fail needs actual gate evidence")
        _clock(payload["clock"])
        _text(payload["reason"])
        _list(payload["evidence_refs"], _reference)
    elif kind == "snapshot":
        _object(payload, "snapshot")
        _snapshot(payload["snapshot"])
    else:
        _usage(payload)
        _require((payload["scope_kind"] == "attempt") == attempt,
                 "attempt usage must identify its attempt")


def _known(value):
    return {"value": value, "reason": None}


def _unknown(reason):
    return {"value": None, "reason": reason}


def _duration(start, end):
    if end is None:
        return _unknown("end not observed")
    start, end = start["payload"]["clock"], end["payload"]["clock"]
    if start["timestamp"]["value"] is None or end["timestamp"]["value"] is None:
        return _unknown("boundary clock unavailable")
    if start["clock_id"] != end["clock_id"]:
        return _unknown("incompatible boundary clocks")
    start, end = start["timestamp"]["value"], end["timestamp"]["value"]
    # datetime truncates RFC 3339 fractions after microseconds; retain them when
    # subtracting so a real positive interval never silently becomes zero.
    whole = (_timestamp(end).replace(microsecond=0) -
             _timestamp(start).replace(microsecond=0)).total_seconds()
    with localcontext() as context:
        context.prec = max(len(start), len(end)) + 20
        def fraction(stamp):
            return Decimal("0." + stamp.split(".", 1)[1][:-1]) if "." in stamp else Decimal(0)

        elapsed = Decimal(int(whole)) + fraction(end) - fraction(start)
        if elapsed < 0:
            return _unknown("reversed boundary clocks")
        seconds = float(elapsed)
        if elapsed and not seconds:
            return _unknown("elapsed time below numeric precision")
    return _known(seconds)


def _usage_totals(runs, usage):
    totals = {}
    observed = {e["run_id"] for e in usage if any(
        e["payload"][key]["value"] is not None for key in USAGE_FIELDS)}
    reason = "no runs observed" if not runs else "no usage observed" if not usage else None
    # Session/delegate scopes cannot assert per-feature allocation in schema 1.
    # Run and attempt measurements are alternatives, not additive coverage.
    grouped = {rid: [e for e in usage if e["run_id"] == rid] for rid in runs}
    ambiguous = any(
        e["payload"]["scope_kind"] in ("session", "delegate") or
        not e["payload"]["disjoint"] or e["payload"]["overlaps_with"] for e in usage)
    ambiguous |= any({e["payload"]["scope_kind"] for e in events} == {"run", "attempt"}
                     for events in grouped.values())
    if reason is None and ambiguous:
        reason = "overlapping or unattributed usage coverage"
    for metric in ("input_tokens", "output_tokens", "cost", "currency"):
        problem = reason
        values = [e["payload"][metric]["value"] for e in usage]
        if problem is None and (any(not events for events in grouped.values()) or
                                any(v is None for v in values)):
            problem = "partial or missing " + metric + " coverage"
        # Attempt scopes cover a run only when every observed attempt has usage.
        for rid, events in grouped.items():
            if events and all(e["payload"]["scope_kind"] == "attempt" for e in events):
                required = runs[rid]["attempts"]
                supplied = {e["attempt_id"] for e in events}
                if not required or supplied != required:
                    problem = problem or "partial attempt coverage"
        currencies = {e["payload"]["currency"]["value"] for e in usage}
        if metric in ("cost", "currency") and (None in currencies or len(currencies) != 1):
            problem = problem or "missing or mixed currency coverage"
        if problem:
            totals[metric] = _unknown(problem)
        elif metric == "currency":
            totals[metric] = _known(values[0])
        else:
            try:
                total = sum(values)
                _number(total)
                totals[metric] = _known(total)
            except (ValueError, OverflowError):
                totals[metric] = _unknown("total exceeds finite numeric range")
    complete = all(v["value"] is not None for v in totals.values())
    totals["coverage"] = {"observed_runs": len(observed), "total_runs": len(runs),
                          "reason": reason or ("complete exposed coverage" if complete else
                                               "partial exposed coverage")}
    return totals


def _derive(events):
    _require(type(events) is list, "expected append-ordered events list")
    runs, attempts, ids, scopes, usage = {}, {}, set(), set(), []
    latest_snapshot = None
    for event in events:
        _event(event)
        eid, kind, rid, aid = (event[k] for k in ("event_id", "type", "run_id", "attempt_id"))
        _require(eid not in ids, "duplicate event ID in stored history")
        ids.add(eid)
        if kind == "phase_start":
            _require(rid not in runs, "run ID already introduced")
            runs[rid] = {"start": event, "end": None, "attempts": set()}
            continue
        _require(rid in runs, "unknown run ID")
        run = runs[rid]
        _require(event["phase"] == run["start"]["phase"], "run phase mismatch")
        if kind == "attempt_start":
            _require(run["end"] is None and aid not in attempts, "closed run or reused attempt ID")
            attempts[aid] = {"start": event, "end": None}
            run["attempts"].add(aid)
        elif aid is not None:
            _require(aid in attempts, "unknown attempt ID")
            attempt = attempts[aid]
            _require(all(event[k] == attempt["start"][k] for k in ("run_id", "chunk_id")),
                     "attempt run/chunk mismatch")
            if kind == "attempt_end":
                _require(run["end"] is None and attempt["end"] is None, "attempt already ended")
                attempt["end"] = event
        if kind == "phase_end":
            _require(run["end"] is None and all(attempts[a]["end"] is not None
                                                for a in run["attempts"]),
                     "run already ended or has open attempts")
            run["end"] = event
        elif kind == "snapshot":
            latest_snapshot = event["payload"]["snapshot"]
        elif kind == "usage":
            scope = event["payload"]["scope_id"]
            _require(scope not in scopes, "usage scope already recorded")
            scopes.add(scope)
            usage.append(event)
    ended = [a["end"]["payload"]["gate_result"] for a in attempts.values() if a["end"]]
    passed, failed = ended.count("passed"), ended.count("failed")
    denominator = passed + failed
    stats = {
        "phase_run_count": len(runs),
        "executed_phase_count": len({r["start"]["phase"] for r in runs.values()}),
        "chunk_attempt_count": len(attempts),
        "elapsed_seconds": {"runs": {rid: _duration(r["start"], r["end"]) for rid, r in runs.items()},
                            "attempts": {aid: _duration(a["start"], a["end"]) for aid, a in attempts.items()}},
        "gate_success": {"numerator": passed, "denominator": denominator,
                         "rate": _known(round(passed / denominator, 6)) if denominator else
                                 _unknown("no eligible gate attempts"),
                         "excluded": {"blocked": ended.count("blocked"), "unrun": ended.count("unrun"),
                                      "unfinished": len(attempts) - len(ended)}},
        "usage": _usage_totals(runs, usage),
    }
    return stats, latest_snapshot


def _same(left, right):
    """JSON equality that does not equate booleans, integers, and floats."""
    if type(left) is not type(right):
        return False
    if type(left) is dict:
        return left.keys() == right.keys() and all(_same(left[k], right[k]) for k in left)
    if type(left) is list:
        return len(left) == len(right) and all(_same(a, b) for a, b in zip(left, right))
    return left == right


def create_record(feature_id, snapshot):
    """Initialize a detached prospective record without reconstructing history."""
    _text(feature_id)
    _snapshot(snapshot)
    return {"schema_version": 1, "feature_id": feature_id, "snapshot": deepcopy(snapshot),
            "history": {"coverage": "prospective", "reason": "no earlier runs observed"},
            "events": [], "statistics": _derive([])[0]}


def validate_record(record):
    """Reject invalid schema/history or statistics inconsistent with observations."""
    _object(record, "schema_version feature_id snapshot history events statistics")
    _require(type(record["schema_version"]) is int and record["schema_version"] == 1,
             "unsupported schema version")
    _text(record["feature_id"])
    _snapshot(record["snapshot"])
    _object(record["history"], "coverage reason")
    _enum(record["history"]["coverage"], ("prospective", "explicit_import"))
    _text(record["history"]["reason"])
    stats, latest = _derive(record["events"])
    if record["history"]["coverage"] == "explicit_import":
        _require(any(e["payload"].get("evidence_refs") for e in record["events"]),
                 "historical import requires explicit evidence references")
    _require(_same(record["statistics"], stats), "statistics do not match event history")
    _require(latest is None or _same(record["snapshot"], latest), "snapshot differs from latest event")


def apply_event(record, event):
    """Return a validated detached record; reject conflicts without changing input."""
    validate_record(record)
    _event(event)
    for existing in record["events"]:
        if existing["event_id"] == event["event_id"]:
            _require(_same(existing, event), "conflicting replay of event ID")
            return deepcopy(record)
    result = deepcopy(record)
    result["events"].append(deepcopy(event))
    result["statistics"], latest = _derive(result["events"])
    if latest is not None:
        result["snapshot"] = deepcopy(latest)
    return result


# ---- Filesystem persistence (single writer; best effort, no durability promise) ----

NAME = "status.json"
LIMIT = 8 * 1024 * 1024
NOTE = ("atomic replace and fsync are best effort; durability across crashes or "
        "concurrent writers is not guaranteed")


class TrackingError(Exception):
    """Tracking refused or unavailable; nothing was claimed as persisted."""


def _flags():
    nofollow, directory = getattr(os, "O_NOFOLLOW", 0), getattr(os, "O_DIRECTORY", 0)
    ops = (os.open, os.rename, os.unlink, os.stat)
    if not nofollow or not directory or any(op not in os.supports_dir_fd for op in ops) or \
            os.stat not in os.supports_follow_symlinks:
        raise TrackingError("tracking unavailable: no-follow directory-relative file operations")
    return nofollow, directory


def _open_dir(path):
    """Open the selected directory component by component, refusing every symlink."""
    nofollow, directory = _flags()
    if type(path) is not str or not path or "\0" in path or ".." in path.split(os.sep):
        raise TrackingError("unsafe feature directory path")
    parts = [p for p in os.path.abspath(path).split(os.sep) if p]
    fd = os.open(os.sep, os.O_RDONLY | directory)
    try:
        for part in parts:
            nxt = os.open(part, os.O_RDONLY | directory | nofollow, dir_fd=fd)
            os.close(fd)
            fd = nxt
    except BaseException:
        os.close(fd)
        raise
    return fd


def _pairs(items):
    keys = [k for k, _ in items]
    if len(set(keys)) != len(keys):
        raise ValueError("duplicate JSON key")
    return dict(items)


def _constant(name):
    raise ValueError("nonfinite JSON number")


def _load(dir_fd, feature_id):
    """Return the validated existing record, or None when status.json is absent."""
    nofollow = _flags()[0]
    try:
        fd = os.open(NAME, os.O_RDONLY | nofollow | getattr(os, "O_NONBLOCK", 0), dir_fd=dir_fd)
    except FileNotFoundError:
        return None
    except OSError as exc:
        raise TrackingError("refusing unsafe status.json destination: %s" % exc) from exc
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise TrackingError("refusing nonregular status.json destination")
        data = b""
        while len(data) <= LIMIT:
            chunk = os.read(fd, 65536)
            if not chunk:
                break
            data += chunk
    except OSError as exc:
        raise TrackingError("cannot read status.json: %s" % exc) from exc
    finally:
        os.close(fd)
    try:
        _require(len(data) <= LIMIT, "status.json too large")
        record = json.loads(data.decode("utf-8"), object_pairs_hook=_pairs, parse_constant=_constant)
        validate_record(record)
    except (ValueError, TypeError, KeyError, RecursionError) as exc:
        raise TrackingError("rejected status.json (left untouched): %s" % exc) from exc
    if record["feature_id"] != feature_id:
        raise TrackingError("rejected status.json (left untouched): feature identity mismatch")
    return record


def _selected(feature_dir, feature_id, create):
    try:
        _text(feature_id)
        fd = _open_dir(feature_dir)
    except ValueError as exc:
        raise TrackingError("invalid feature ID") from exc
    except FileNotFoundError:
        if create:
            raise TrackingError("feature directory does not exist; it is not created here")
        return None
    except OSError as exc:
        raise TrackingError("cannot use feature directory (symlinks refused): %s" % exc) from exc
    return fd


def read_status(feature_dir, feature_id):
    """Read-only validation. Never creates files or directories."""
    fd = _selected(feature_dir, feature_id, create=False)
    if fd is None:
        record = None
    else:
        try:
            record = _load(fd, feature_id)
        finally:
            os.close(fd)
    if record is None:
        return {"result": "absent", "record": None,
                "note": "status.json absent; tracking not initialized (read mode does not initialize)"}
    return {"result": "valid", "record": record}


def write_status(feature_dir, feature_id, init_snapshot=None, new_event=None):
    """Create (needs init_snapshot) or append one event; exact replay writes nothing."""
    fd = _selected(feature_dir, feature_id, create=True)
    try:
        existing = _load(fd, feature_id)
        try:
            if existing is None:
                _require(init_snapshot is not None, "status.json absent: an initial snapshot is required")
                record = create_record(feature_id, init_snapshot)
            else:
                record = existing
            if new_event is not None:
                record = apply_event(record, new_event)
            validate_record(record)
        except (ValueError, TypeError, KeyError, RecursionError) as exc:
            raise TrackingError("rejected input (nothing written): %s" % exc) from exc
        if existing is not None and _same(existing, record):
            return {"result": "unchanged", "note": "exact replay or no change; nothing written"}
        _replace(fd, record)
        return {"result": "created" if existing is None else "updated", "note": NOTE}
    finally:
        os.close(fd)


def _replace(dir_fd, record):
    nofollow = _flags()[0]
    tmp, tmp_fd = None, None
    try:
        data = (json.dumps(record, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode("utf-8")
        if len(data) > LIMIT:  # never write a record this helper would refuse to read
            raise TrackingError("record would exceed the %d-byte limit; previous status.json preserved" % LIMIT)
        name = ".status.json.%s.tmp" % secrets.token_hex(8)
        tmp_fd = os.open(name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | nofollow, 0o644, dir_fd=dir_fd)
        tmp = name
        view = memoryview(data)
        while view:
            written = os.write(tmp_fd, view)
            if written <= 0:
                raise OSError("zero-byte write")
            view = view[written:]
        os.fsync(tmp_fd)
        os.close(tmp_fd)
        tmp_fd = None
        try:  # destination must still be absent or a regular file
            if not stat.S_ISREG(os.stat(NAME, dir_fd=dir_fd, follow_symlinks=False).st_mode):
                raise TrackingError("refusing nonregular status.json destination")
        except FileNotFoundError:
            pass
        os.rename(tmp, NAME, src_dir_fd=dir_fd, dst_dir_fd=dir_fd)  # POSIX rename replaces atomically
        tmp = None
    except TrackingError:
        raise
    except Exception as exc:
        raise TrackingError("write failed; previous status.json preserved: %s" % exc) from exc
    finally:
        if tmp_fd is not None:
            os.close(tmp_fd)
        if tmp is not None:  # only the temporary file created by this call
            try:
                os.unlink(tmp, dir_fd=dir_fd)
            except OSError:
                pass
    try:
        os.fsync(dir_fd)
    except OSError:
        pass


def _json_input(source):
    try:
        if source == "-":
            text = sys.stdin.read(LIMIT + 1)
        else:
            with open(source, encoding="utf-8") as handle:
                text = handle.read(LIMIT + 1)
        _require(len(text) <= LIMIT, "input too large")
        return json.loads(text, object_pairs_hook=_pairs, parse_constant=_constant)
    except (OSError, ValueError) as exc:
        raise TrackingError("cannot read JSON input %s: %s" % (source, exc)) from exc


def main(argv=None):
    parser = argparse.ArgumentParser(description="Safe feature status.json read/write.")
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("read", "write"):
        cmd = sub.add_parser(name)
        cmd.add_argument("feature_dir", help="explicit selected feature directory")
        cmd.add_argument("--feature-id", required=True)
    sub.choices["write"].add_argument("--snapshot", help="JSON file or - ; used only to initialize")
    sub.choices["write"].add_argument("--event", help="JSON file or - ; one event to append")
    args = parser.parse_args(argv)
    try:
        if args.command == "read":
            result = read_status(args.feature_dir, args.feature_id)
        else:
            if args.snapshot == "-" and args.event == "-":
                raise TrackingError("only one input may be read from stdin")
            snap = _json_input(args.snapshot) if args.snapshot else None
            ev = _json_input(args.event) if args.event else None
            if snap is None and ev is None:
                raise TrackingError("write needs --snapshot and/or --event")
            result = write_status(args.feature_dir, args.feature_id, snap, ev)
    except TrackingError as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
