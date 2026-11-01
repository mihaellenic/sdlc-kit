"""Pure record tests: no feature files or harness telemetry are created."""

import copy
from pathlib import Path
import types
import unittest


PATH = Path(__file__).resolve().parents[1] / "skills/sdlc-status/references/status_tracking.py"
tracking = types.ModuleType("status_tracking")
# Loading the pure helper must not leave bytecode in the distributed bundle.
exec(compile(PATH.read_text(encoding="utf-8"), str(PATH), "exec"), tracking.__dict__)

PHASES = ("define", "assess", "strategize", "execute", "verify")


def known(value):
    return {"value": value, "reason": None}


def unknown(reason="not exposed"):
    return {"value": None, "reason": reason}


def snapshot():
    return {
        "observed_at": unknown(),
        "context": {"revision": unknown(), "dirty": unknown(),
                    "input_fingerprint": unknown(), "dependency_scope": [],
                    "artifacts": [{"path": "definition.md", "version": 1, "status": "draft"}]},
        "currency": "unknown", "currency_reason": "not inspected",
        "workflow_state": None, "state_reason": "unresolved draft",
        "current_phase": "define",
        "phases": {p: {"completion": "draft" if p == "define" else "not_started",
                        "skip": None, "validation_outcome": None} for p in PHASES},
        "blockers": [], "next_action": "Resolve draft",
    }


def clock(second=0, source="test"):
    return {"timestamp": known(f"2026-11-01T00:00:{second:02d}Z"), "clock_id": source}


def event(kind, eid, run="r", phase="execute", attempt=None, chunk=None, **payload):
    return {"event_id": eid, "type": kind, "phase": phase, "run_id": run,
            "attempt_id": attempt, "chunk_id": chunk, "observed_at": unknown(),
            "payload": payload}


def usage(scope="scope", **changes):
    result = {"source": "harness exposed final measurement", "scope_id": scope,
              "scope_kind": "run", "overlaps_with": [], "disjoint": True,
              "actual_model_id": known("provider/model"), "input_tokens": known(10),
              "output_tokens": known(5), "cost": known(0.1), "currency": known("USD")}
    result.update(changes)
    return result


class StatusTracking(unittest.TestCase):
    def setUp(self):
        self.record = tracking.create_record("feature", snapshot())

    def apply(self, kind, eid, **kwargs):
        self.record = tracking.apply_event(self.record, event(kind, eid, **kwargs))
        return self.record

    def start(self, run="r", phase="execute", sample=None):
        return self.apply("phase_start", "start-" + run, run=run, phase=phase,
                          clock=clock() if sample is None else sample)

    def test_initialization_is_prospective_and_does_not_infer_history(self):
        self.assertIsNone(self.record["snapshot"]["workflow_state"])
        self.assertEqual(self.record["history"]["coverage"], "prospective")
        stats = self.record["statistics"]
        self.assertEqual(stats["phase_run_count"], 0)
        self.assertIsNone(stats["gate_success"]["rate"]["value"])
        self.assertIsNone(stats["usage"]["input_tokens"]["value"])
        self.assertIsNone(tracking.validate_record(self.record))

    def test_loading_helper_does_not_create_bytecode(self):
        self.assertFalse(list(PATH.parent.glob("__pycache__/status_tracking.*.pyc")))

    def test_all_phases_and_new_invocations_preserve_history_and_snapshots(self):
        initial = copy.deepcopy(self.record["snapshot"])
        for phase in PHASES:
            self.start(phase, phase)
            self.apply("phase_end", "end-" + phase, run=phase, phase=phase,
                       clock=clock(3), completion="draft", validation_outcome=None,
                       reason="draft observation", evidence_refs=[])
        self.start("retry", "define")
        self.assertEqual(self.record["statistics"]["phase_run_count"], 6)
        self.assertEqual(self.record["statistics"]["executed_phase_count"], 5)
        self.assertEqual(self.record["snapshot"], initial)
        self.assertEqual(self.record["statistics"]["elapsed_seconds"]["runs"]["define"], known(3.0))
        self.assertIsNone(self.record["statistics"]["elapsed_seconds"]["runs"]["retry"]["value"])

    def test_replay_is_exact_and_inputs_are_not_mutated(self):
        before = copy.deepcopy(self.record)
        start = event("phase_start", "one", clock=clock())
        result = tracking.apply_event(self.record, start)
        self.assertEqual(self.record, before)
        self.assertEqual(tracking.apply_event(result, start), result)
        start["payload"]["clock"]["clock_id"] = "changed"
        with self.assertRaises(ValueError):
            tracking.apply_event(result, start)
        self.assertEqual(result["events"][0]["payload"]["clock"]["clock_id"], "test")

    def test_gate_denominator_counts_only_pass_fail_attempts_and_retries(self):
        self.start()
        for i, outcome in enumerate(("passed", "failed", "passed", "blocked", "unrun")):
            aid = str(i)
            self.apply("attempt_start", "a" + aid, attempt=aid, chunk="C2", clock=clock())
            self.apply("attempt_end", "b" + aid, attempt=aid, chunk="C2", clock=clock(2),
                       gate_result=outcome, reason="observed", evidence_refs=["execution.md#gate"]
                       if outcome in ("passed", "failed") else [])
        self.apply("attempt_start", "unfinished", attempt="open", chunk="C2", clock=clock())
        stats = self.record["statistics"]
        self.assertEqual(stats["chunk_attempt_count"], 6)
        self.assertEqual(stats["gate_success"], {
            "numerator": 2, "denominator": 3, "rate": known(0.666667),
            "excluded": {"blocked": 1, "unrun": 1, "unfinished": 1}})

    def test_unknown_incompatible_reversed_and_zero_clocks(self):
        cases = [(clock(), clock(), 0), (clock(2), clock(1), None),
                 (clock(), clock(1, "other"), None),
                 ({"timestamp": unknown("no clock"), "clock_id": None}, clock(), None)]
        for i, (start, end, expected) in enumerate(cases):
            run = str(i)
            self.start(run, sample=start)
            self.apply("phase_end", "end" + run, run=run, clock=end,
                       completion="incomplete", validation_outcome="blocked",
                       reason="stopped", evidence_refs=[])
            duration = self.record["statistics"]["elapsed_seconds"]["runs"][run]
            self.assertEqual(duration["value"], expected)
            if expected is None:
                self.assertTrue(duration["reason"])

    def test_submicrosecond_clock_samples_do_not_become_invented_zero(self):
        start, end = clock(), clock()
        start["timestamp"] = known("2026-11-01T00:00:00.123456789Z")
        end["timestamp"] = known("2026-11-01T00:00:00.123456790Z")
        self.start(sample=start)
        self.apply("phase_end", "end", clock=end, completion="complete",
                   validation_outcome=None, reason="observed", evidence_refs=[])
        self.assertEqual(self.record["statistics"]["elapsed_seconds"]["runs"]["r"], known(1e-9))

    def test_snapshot_replacement_is_explicit_and_validated(self):
        self.start()
        new = snapshot()
        new.update(currency="stale", currency_reason="changed inputs")
        self.apply("snapshot", "snap", snapshot=new)
        self.assertEqual(self.record["snapshot"], new)
        corrupted = copy.deepcopy(self.record)
        corrupted["snapshot"]["next_action"] = "other"
        with self.assertRaises(ValueError):
            tracking.validate_record(corrupted)

    def test_usage_complete_partial_missing_and_disjoint_runs(self):
        self.start()
        self.apply("usage", "u1", **usage())
        totals = self.record["statistics"]["usage"]
        self.assertEqual(totals["input_tokens"], known(10))
        self.start("r2")
        self.assertIsNone(self.record["statistics"]["usage"]["input_tokens"]["value"])
        self.apply("usage", "u2", run="r2", **usage("s2", output_tokens=unknown()))
        totals = self.record["statistics"]["usage"]
        self.assertEqual(totals["input_tokens"], known(20))
        self.assertIsNone(totals["output_tokens"]["value"])
        self.assertEqual(totals["coverage"]["observed_runs"], 2)
        self.assertEqual(self.record["events"][1]["payload"]["actual_model_id"], known("provider/model"))

    def test_ambiguous_overlapping_and_unallocated_usage_is_not_summed(self):
        for changes in ({"disjoint": False}, {"overlaps_with": ["external"]},
                        {"scope_kind": "session"}, {"scope_kind": "delegate"}):
            with self.subTest(changes=changes):
                record = tracking.create_record("feature", snapshot())
                record = tracking.apply_event(record, event("phase_start", "s", clock=clock()))
                record = tracking.apply_event(record, event("usage", "u", **usage(**changes)))
                self.assertIsNone(record["statistics"]["usage"]["input_tokens"]["value"])

    def test_mixed_currency_and_run_attempt_double_coverage_is_unknown(self):
        self.start()
        self.apply("usage", "u1", **usage())
        self.start("r2")
        self.apply("usage", "u2", run="r2", **usage("s2", currency=known("EUR")))
        self.assertIsNone(self.record["statistics"]["usage"]["cost"]["value"])
        self.apply("attempt_start", "a", attempt="a", chunk="C2", clock=clock())
        self.apply("usage", "u3", attempt="a", chunk="C2", **usage("s3", scope_kind="attempt"))
        self.assertIsNone(self.record["statistics"]["usage"]["input_tokens"]["value"])

    def test_event_reference_and_boundary_errors_preserve_record(self):
        self.start()
        invalid = [event("phase_start", "dup", clock=clock()),
                   event("phase_end", "missing", run="absent", clock=clock(), completion="complete",
                         validation_outcome=None, reason="done", evidence_refs=[]),
                   event("usage", "wrong-phase", phase="verify", **usage()),
                   event("attempt_start", "bad", attempt="a", chunk=None, clock=clock()),
                   event("attempt_end", "unknown", attempt="a", chunk="C2", clock=clock(),
                         gate_result="passed", reason="done", evidence_refs=["execution.md"])]
        before = copy.deepcopy(self.record)
        for value in invalid:
            with self.subTest(value=value), self.assertRaises(ValueError):
                tracking.apply_event(self.record, value)
            self.assertEqual(self.record, before)
        self.apply("attempt_start", "a", attempt="a", chunk="C2", clock=clock())
        with self.assertRaises(ValueError):
            self.apply("phase_end", "end", clock=clock(), completion="complete",
                       validation_outcome=None, reason="done", evidence_refs=[])

    def test_strict_schema_types_unknown_fields_timestamps_and_statistics(self):
        mutations = [lambda r: r.update(schema_version=True), lambda r: r.update(schema_version=2),
                     lambda r: r.update(extra=1), lambda r: r["snapshot"].update(extra=1),
                     lambda r: r["snapshot"]["context"]["dirty"].update(value=0, reason=None),
                     lambda r: r["snapshot"]["observed_at"].update(value="2026-02-30T00:00:00Z", reason=None),
                     lambda r: r["snapshot"]["phases"]["define"].update(skip={"reason": "skip", "source_ref": "definition.md"}),
                     lambda r: r["statistics"].update(phase_run_count=True),
                     lambda r: r["history"].update(coverage="complete")]
        for mutation in mutations:
            value = copy.deepcopy(self.record)
            mutation(value)
            with self.subTest(value=value), self.assertRaises(ValueError):
                tracking.validate_record(value)

    def test_invalid_usage_and_duplicate_scope_rejected(self):
        self.start()
        for changes in ({"input_tokens": known(True)}, {"cost": known(float("nan"))},
                        {"cost": known(-1)}, {"cost": known(1), "currency": unknown()},
                        {"extra": 1}, {"actual_model_id": {"value": "model", "reason": "guess"}}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                self.apply("usage", "bad", **usage(**changes))
        self.apply("usage", "valid", **usage())
        with self.assertRaises(ValueError):
            self.apply("usage", "duplicate", **usage())

    def test_disjoint_scopes_within_one_run_and_attempt_are_additive(self):
        self.start()
        self.apply("attempt_start", "a", attempt="a", chunk="C2", clock=clock())
        for i in range(2):
            self.apply("usage", "u" + str(i), attempt="a", chunk="C2",
                       **usage("s" + str(i), scope_kind="attempt"))
        self.assertEqual(self.record["statistics"]["usage"]["input_tokens"], known(20))
        record = tracking.create_record("feature", snapshot())
        record = tracking.apply_event(record, event("phase_start", "s", clock=clock()))
        for i in range(2):
            record = tracking.apply_event(record, event("usage", "u" + str(i),
                                                       **usage("s" + str(i))))
        self.assertEqual(record["statistics"]["usage"]["input_tokens"], known(20))

    def test_recommended_tiers_are_not_actual_model_ids(self):
        self.start()
        for tier in ("low-cost", "standard", "frontier"):
            with self.subTest(tier=tier), self.assertRaises(ValueError):
                self.apply("usage", "tier", **usage(actual_model_id=known(tier)))

    def test_attempt_scopes_require_every_observed_attempt_for_coverage(self):
        self.start()
        for aid in ("a", "b"):
            self.apply("attempt_start", "start" + aid, attempt=aid, chunk="C2", clock=clock())
        self.apply("usage", "u", attempt="a", chunk="C2", **usage(scope_kind="attempt"))
        self.assertIsNone(self.record["statistics"]["usage"]["input_tokens"]["value"])
        self.apply("usage", "u2", attempt="b", chunk="C2", **usage("s2", scope_kind="attempt"))
        self.assertEqual(self.record["statistics"]["usage"]["input_tokens"], known(20))

    def test_closed_runs_accept_final_usage_and_snapshot_but_not_new_attempts(self):
        self.start()
        self.apply("phase_end", "end", clock=clock(), completion="complete",
                   validation_outcome="failed", reason="completed, failing check", evidence_refs=[])
        self.apply("usage", "usage", **usage())
        self.apply("snapshot", "snapshot", snapshot=snapshot())
        with self.assertRaises(ValueError):
            self.apply("attempt_start", "a", attempt="a", chunk="C2", clock=clock())
        with self.assertRaises(ValueError):
            self.apply("phase_end", "end2", clock=clock(), completion="complete",
                       validation_outcome=None, reason="done", evidence_refs=[])

    def test_attempt_ids_fix_chunk_and_run_and_allow_only_one_end(self):
        self.start()
        self.start("other")
        self.apply("attempt_start", "a", attempt="a", chunk="C2", clock=clock())
        end = event("attempt_end", "end", attempt="a", chunk="C2", clock=clock(),
                    gate_result="passed", reason="actual gate", evidence_refs=["execution.md#gate"])
        for changes in ({"chunk_id": "C3"}, {"run_id": "other"}):
            bad = dict(end, **changes)
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                tracking.apply_event(self.record, bad)
        self.record = tracking.apply_event(self.record, end)
        with self.assertRaises(ValueError):
            tracking.apply_event(self.record, dict(end, event_id="again"))

    def test_unknown_fields_at_each_nested_object_level(self):
        paths = [("history",), ("snapshot", "observed_at"), ("snapshot", "context"),
                 ("snapshot", "context", "artifacts", 0),
                 ("snapshot", "phases", "define"), ("statistics", "gate_success"),
                 ("statistics", "usage", "coverage")]
        for path in paths:
            value = copy.deepcopy(self.record)
            target = value
            for key in path:
                target = target[key]
            target["unknown"] = True
            with self.subTest(path=path), self.assertRaises(ValueError):
                tracking.validate_record(value)
        for path in ((), ("payload",), ("payload", "clock"),
                     ("payload", "clock", "timestamp")):
            value = event("phase_start", "s", clock=clock())
            target = value
            for key in path:
                target = target[key]
            target["unknown"] = True
            with self.subTest(path=path), self.assertRaises(ValueError):
                tracking.apply_event(self.record, value)

    def test_import_needs_recorded_evidence_and_does_not_infer_counts(self):
        imported = copy.deepcopy(self.record)
        imported["history"] = {"coverage": "explicit_import", "reason": "import from execution.md"}
        with self.assertRaises(ValueError):
            tracking.validate_record(imported)
        self.start()
        self.apply("phase_end", "end", clock=clock(), completion="complete",
                   validation_outcome=None, reason="explicit import", evidence_refs=["execution.md#run"])
        self.record["history"] = imported["history"]
        tracking.validate_record(self.record)
        self.assertEqual(self.record["statistics"]["phase_run_count"], 1)


if __name__ == "__main__":
    unittest.main()
