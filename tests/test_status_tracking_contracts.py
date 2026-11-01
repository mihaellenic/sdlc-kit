"""C1 field/policy checks, not runtime tracking or agent compliance proof."""

import json
import re
import unittest

from test_contracts import ARTIFACTS, phase_fields, read, section


class StatusTrackingContracts(unittest.TestCase):
    def test_supporting_record_keeps_five_canonical_artifacts(self):
        body = section(read("artifacts"), "Feature status tracking")
        self.assertIn("not a sixth canonical artifact", body)
        self.assertIn("not a prerequisite", body)
        canonical = section(read("artifacts"), "Canonical artifacts")
        self.assertEqual(re.findall(r"^- `([^`]+)`", canonical, re.M), ARTIFACTS)

    def test_record_has_concrete_versioned_example(self):
        body = section(read("artifacts"), "Feature status tracking")
        example = json.loads(re.search(r"```json\n(.*?)\n```", body, re.S).group(1))
        self.assertEqual(set(example), {"schema_version", "feature_id", "snapshot",
                                        "history", "events", "statistics"})
        self.assertEqual(example["schema_version"], 1)
        self.assertIsNone(example["snapshot"]["workflow_state"])
        self.assertEqual(example["statistics"]["elapsed_seconds"],
                         {"runs": {}, "attempts": {}})
        self.assertIn("unknown fields", body)
        self.assertIn("unsupported versions", body)

    def test_events_have_stable_identity_and_explicit_payloads(self):
        body = section(read("artifacts"), "Feature status tracking")
        for field in ("event_id", "run_id", "attempt_id", "chunk_id", "observed_at",
                      "phase_start", "phase_end", "attempt_start", "attempt_end",
                      "snapshot", "usage", "payload", "evidence_refs"):
            self.assertIn(f"`{field}`", body)
        for phrase in ("identical replay", "conflicting replay", "new run",
                       "unfinished", "not inferred", "caller-supplied"):
            self.assertIn(phrase, body)

    def test_clocks_and_field_level_usage_are_honest(self):
        body = section(read("artifacts"), "Feature status tracking")
        for field in ("clock_id", "elapsed_seconds", "reason", "actual_model_id",
                      "source", "scope_id", "overlaps_with", "input_tokens",
                      "output_tokens", "cost", "currency"):
            self.assertIn(f"`{field}`", body)
        for phrase in ("UTC", "reversed", "file modification times", "recommended",
                       "disjoint", "field-level", "raw prompts"):
            self.assertIn(phrase, body)

    def test_statistics_define_denominator_and_unknowns(self):
        body = section(read("artifacts"), "Feature status tracking")
        for phrase in ("numerator", "denominator", "2/3", "six decimal places",
                       "baseline", "verification checks", "blocked", "unrun",
                       "zero denominator", "history coverage"):
            self.assertIn(phrase, body)

    def test_every_mutating_phase_has_only_bounded_tracking_exception(self):
        for phase in ("define", "assess", "strategize", "execute", "verify"):
            with self.subTest(phase=phase):
                self.assertIn("Tracking write exception", phase_fields(phase)["Read-only"])
                self.assertNotIn("status.json", phase_fields(phase)["Required artifacts"])
        body = section(read("lifecycle"), "Tracking write exception")
        for phrase in ("selected feature", "status.json", "temporary siblings",
                       "phase start", "phase end", "chunk-attempt", "draft",
                       "early exits", "hard interruption", "no arbitrary supporting files"):
            self.assertIn(phrase, body)

    def test_status_and_persistence_never_bypass_safety(self):
        body = section(read("lifecycle"), "Tracking write exception")
        for phrase in ("atomic replacement", "symlinks", "nonregular", "malformed",
                       "unsupported", "identity mismatch", "previous bytes",
                       "permission", "single-writer", "created by this write"):
            self.assertIn(phrase, body)
        self.assertIn("never writes or repairs `status.json`", phase_fields("status")["Read-only"])
        for phrase in ("canonical artifacts first", "stale", "blockers", "fingerprints"):
            self.assertIn(phrase, body)


if __name__ == "__main__":
    unittest.main()


GUIDE = "skills/sdlc-status/references/status-tracking.md"


def guide_text():
    from test_contracts import REPO
    return (REPO / GUIDE).read_text(encoding="utf-8")


def flat(text):
    return re.sub(r"\s+", " ", text.lower())


class BoundaryClockAndOutcomeWording(unittest.TestCase):
    """Structural wording checks only; they cannot show that agents comply."""

    def test_contract_and_guide_state_how_to_read_boundary_clock(self):
        contract = flat(section(read("artifacts"), "Feature status tracking"))
        for name, text in (("contract", contract), ("guide", flat(guide_text()))):
            self.assertIn("read from the clock at that moment", text, name)
            self.assertIn("immediately before the event is written", text, name)
            self.assertIn("date -u +%y-%m-%dt%h:%m:%sz", text, name)
            for word in ("estimated", "rounded", "extrapolated", "copied from an earlier reading",
                         "backfilled"):
                self.assertIn(word, text, f"{name}: {word}")
            self.assertRegex(text, r"no clock reading[^.]*unknown[^.]*reason", name)
            self.assertRegex(text, r"null elapsed is correct[^.]*invented one is not", name)
            self.assertRegex(text, r"end[^.]*not[^.]*pre-recorded[^.]*after the phase work ends", name)

    def test_only_verify_records_non_null_phase_outcome(self):
        contract = flat(section(read("artifacts"), "Feature status tracking"))
        for name, text in (("contract", contract), ("guide", flat(guide_text()))):
            self.assertRegex(
                text,
                r"`define`, `assess`, `strategize` and `execute` runs record `validation_outcome` null",
                name)
            self.assertIn("support `implemented`, not `verified`", text, name)
            self.assertIn("only a verify run may record a non-null phase `validation_outcome`", text, name)
