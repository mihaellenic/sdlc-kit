"""C4 wiring checks: skill wording is structural; fixtures use the helper only.

Structural assertions show the skills state the obligations. They are not proof
that an agent follows them. Fixture sequences exercise the helper in temporary
directories and are helper evidence, not real agent lifecycle evidence.
"""

import json
from pathlib import Path
import re
import tempfile
import unittest

from test_contracts import section
from test_status_persistence import tree
from test_status_tracking import clock, event, known, snapshot, tracking, unknown

REPO = Path(__file__).resolve().parents[1]
SKILLS = REPO / "skills"
SCENARIOS = REPO / "tests" / "scenarios.md"
RECORDING = ("define", "assess", "strategize", "execute", "verify")
LINK = re.compile(r"\]\(([^)\s#]+)(?:#[^)\s]*)?\)")


def skill(name):
    return (SKILLS / f"sdlc-{name}" / "SKILL.md").read_text(encoding="utf-8")


def tracking_instructions(name):
    return section(skill(name), "Tracking").lower()


def sentences(text):
    return re.split(r"(?<=[.;])\s+|\n", text)


class SkillWiring(unittest.TestCase):
    def test_every_local_link_resolves_and_tracking_is_linked(self):
        for name in RECORDING + ("status",):
            path = SKILLS / f"sdlc-{name}" / "SKILL.md"
            targets = LINK.findall(path.read_text(encoding="utf-8"))
            for target in targets:
                if "://" not in target:
                    self.assertTrue((path.parent / target).resolve().is_file(), f"{name}: {target}")
            self.assertTrue(any(t.endswith("status-tracking.md") for t in targets), name)
        for name in RECORDING:
            self.assertIn("tracking-write-exception", skill(name), name)
            self.assertIn("feature-status-tracking", skill(name), name)

    def test_recording_skills_record_start_end_and_keep_start_distinct(self):
        for name in RECORDING:
            with self.subTest(skill=name):
                lower = tracking_instructions(name)
                self.assertIn("automatically record", lower)
                self.assertRegex(lower, r"run start[^.\n]*before")
                self.assertRegex(lower, r"run end[^.\n]*control permits")
                self.assertIn("a start is not completion", lower)
                self.assertRegex(lower, r"hard-interrupted[^.\n]*open")
                self.assertRegex(lower, r"never[^.\n]*fabricat")
                self.assertRegex(lower, r"never[^.\n]*(satisf|upgrade)")
                self.assertNotIn("#automatic-phase-recording", lower)

    def test_recording_skills_disclose_denied_or_unavailable_writer(self):
        for name in RECORDING:
            with self.subTest(skill=name):
                lower = tracking_instructions(name)
                self.assertRegex(lower, r"denied[^.\n]*unavailable[^.\n]*before")
                self.assertIn("tracking unavailable", lower)
                self.assertRegex(lower, r"never[^.\n]*claim[^.\n]*persist")
                self.assertRegex(lower, r"never[^.\n]*bypass")
                self.assertRegex(lower, r"never[^.\n]*install")

    def test_define_and_early_exits_keep_drafts_undefined(self):
        lower = skill("define").lower()
        self.assertRegex(lower, r"draft[^.\n]*(is )?not `defined`")
        for name in RECORDING:
            self.assertRegex(skill(name).lower(), r"draft|blocked|early exit", name)
            self.assertIn("early exit", skill(name).lower(), name)

    def test_execute_records_attempt_boundaries_retries_and_linked_evidence(self):
        lower = tracking_instructions("execute")
        self.assertRegex(lower, r"attempt start[^.\n]*end[^.\n]*gate-attempt boundar")
        self.assertRegex(lower, r"retr(y|ies)[^.\n]*new attempt")
        self.assertRegex(lower, r"resum[^.\n]*reuse")
        self.assertRegex(lower, r"link[^.\n]*`execution\.md`[^.\n]*reference")
        self.assertRegex(lower, r"tracking is not evidence")
        self.assertRegex(lower, r"baseline[^.\n]*verification[^.\n]*not[^.\n]*attempt")
        self.assertRegex(lower, r"actual model[^.\n]*only[^.\n]*exposes")
        self.assertRegex(lower, r"requested or assumed models are not observations")

    def test_execution_template_has_one_tracking_line(self):
        template = (SKILLS / "sdlc-execute/references/execution-template.md").read_text(
            encoding="utf-8")
        lines = [l for l in template.splitlines() if l.startswith("- Tracking:")]
        self.assertEqual(len(lines), 1)
        self.assertIn("not evidence", lines[0].lower())

    def test_verify_records_boundaries_only_and_excludes_tracking_from_fingerprints(self):
        lower = skill("verify").lower()
        self.assertRegex(lower, r"run boundaries only")
        self.assertRegex(lower, r"tracking[^.\n]*(excluded|never enter)[^.\n]*fingerprint")
        self.assertRegex(lower, r"tracking is not evidence")

    def test_status_stays_read_only_and_reads_tracking_last(self):
        text = skill("status")
        lower = text.lower()
        for sentence in sentences(text):
            if "status.json" in sentence:
                self.assertRegex(sentence.lower(), r"never|not|read-only|limitation|reads?",
                                 sentence)
        self.assertRegex(lower, r"never[^.\n]*(creates?|updates?|repairs?)[^.\n]*`?status\.json")
        self.assertRegex(lower, r"even for a requested report")
        for sentence in sentences(text):
            if "tracking write exception" in sentence.lower():
                self.assertRegex(sentence.lower(), r"does not|never|not", sentence)
        steps = lower[lower.index("## steps"):]
        self.assertLess(steps.index("canonical"), steps.index("`status.json`"))
        self.assertRegex(lower, r"before[^.\n]*(reading|consulting)[^.\n]*`status\.json`|then[^.\n]*`status\.json`")
        self.assertRegex(lower, r"missing[^.\n]*malformed[^.\n]*unsupported[^.\n]*tracking limitation")
        self.assertRegex(lower, r"tracking limitation, not a prerequisite")
        policy = section((REPO / "contracts/lifecycle.md").read_text(), "Tracking write exception")
        self.assertIn("cached `verified` cannot override changed inputs", policy)
        self.assertRegex(lower, r"active blockers win")
        self.assertIn("canonical-supported state", lower)
        self.assertIn("next valid action", lower)
        self.assertIn("read mode", lower)

    def test_status_template_has_short_tracking_section(self):
        text = (SKILLS / "sdlc-status/references/status-template.md").read_text(encoding="utf-8")
        body = section(text, "Tracking")
        for word in ("present", "absent", "stale", "conflicting", "limitation"):
            self.assertIn(word, body.lower())
        self.assertLess(len(body.strip().splitlines()), 6)

    def test_actual_usage_is_recorded_without_model_routing(self):
        for name in RECORDING:
            lower = tracking_instructions(name)
            self.assertIn("`usage`", lower, name)
            self.assertIn("recording-the-model", lower, name)
            self.assertNotIn("Model tier", skill(name))
        self.assertIn("attempt-scoped", tracking_instructions("execute"))
        guide = (SKILLS / "sdlc-status/references/status-tracking.md").read_text().lower()
        self.assertIn("a model you merely requested", guide)
        self.assertIn("if none is exposed", guide)

    def test_skills_do_not_duplicate_the_field_schema(self):
        for name in RECORDING + ("status",):
            text = skill(name)
            for token in ("schema_version", "event_id", "attempt_id", "clock_id", "scope_id",
                          "overlaps_with", "evidence_refs", "numerator", "denominator",
                          "actual_model_id", "input_tokens", "dependency_scope"):
                self.assertNotIn(token, text, f"{name} repeats schema field {token}")
            self.assertNotIn("```", text, name)

    def test_recording_skills_read_boundary_clock_and_never_estimate(self):
        for name in RECORDING:
            with self.subTest(skill=name):
                lower = " ".join(tracking_instructions(name).split())
                self.assertRegex(lower, r"read[^.]*boundary[^.]*clock[^.]*at that moment")
                for word in ("estimate", "round", "backfill"):
                    self.assertIn(word, lower)

    def test_skill_length_stays_modest(self):
        limits = {"define": 60, "assess": 60, "strategize": 60,
                  "execute": 70, "verify": 70, "status": 70}
        for name, limit in limits.items():
            self.assertLess(len(skill(name).splitlines()), limit, name)

    def test_no_wording_asks_for_installation_or_background_work(self):
        for name in RECORDING + ("status",):
            lower = skill(name).lower()
            self.assertNotRegex(lower, r"(pip|npm|pnpm) install|background (process|daemon)", name)


class Scenarios(unittest.TestCase):
    TITLES = (
        "Draft definition with tracking",
        "Retry and resume with tracking",
        "Stale verified snapshot",
        "Active blocker over cached snapshot",
        "Denied tracking writer",
        "Absent usage telemetry",
        "Missing status JSON",
    )

    def test_each_tracking_scenario_has_setup_expected_and_must_not(self):
        text = SCENARIOS.read_text(encoding="utf-8")
        for title in self.TITLES:
            body = section(text, title)
            for label in ("Setup:", "Expected:", "Must not:"):
                self.assertIn(label, body, f"{title} lacks {label}")

    def test_scenarios_name_key_behavior(self):
        text = SCENARIOS.read_text(encoding="utf-8")
        needles = {
            "Draft definition with tracking": ("not `defined`", "run end"),
            "Retry and resume with tracking": ("new attempt", "reuse"),
            "Stale verified snapshot": ("stale", "implemented"),
            "Active blocker over cached snapshot": ("blocked", "blocker"),
            "Denied tracking writer": ("tracking unavailable", "denial"),
            "Absent usage telemetry": ("unknown", "assumed", "required usage events"),
            "Missing status JSON": ("tracking limitation", "read-only"),
        }
        for title, words in needles.items():
            body = section(text, title).lower()
            for word in words:
                self.assertIn(word.lower(), body, f"{title} lacks {word}")


class FixtureSequences(unittest.TestCase):
    """Helper-level simulations of the sequences the skills describe."""

    def setUp(self):
        holder = tempfile.TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        self.root = holder.name
        self.dir = str(Path(self.root).resolve() / "feat")
        Path(self.dir).mkdir()
        self.target = Path(self.dir) / "status.json"

    def write(self, ev=None, snap=True):
        return tracking.write_status(self.dir, "feat", snapshot() if snap else None, ev)

    def record(self):
        return json.loads(self.target.read_text(encoding="utf-8"))

    def test_draft_definition_run_leaves_state_null_and_start_uncounted_as_completion(self):
        self.write()
        self.write(event("phase_start", "s1", run="d1", phase="define", clock=clock()),
                   snap=False)
        mid = self.record()
        self.assertEqual(mid["statistics"]["phase_run_count"], 1)
        self.assertIsNone(mid["statistics"]["elapsed_seconds"]["runs"]["d1"]["value"])
        self.write(event("phase_end", "e1", run="d1", phase="define", clock=clock(4),
                         completion="draft", validation_outcome=None,
                         reason="user-owned questions unresolved",
                         evidence_refs=[]), snap=False)
        done = self.record()
        self.assertIsNone(done["snapshot"]["workflow_state"])
        self.assertEqual(done["snapshot"]["phases"]["define"]["completion"], "draft")
        self.assertEqual(done["statistics"]["elapsed_seconds"]["runs"]["d1"], known(4.0))
        self.assertEqual(done["statistics"]["gate_success"]["denominator"], 0)
        self.assertIsNone(done["statistics"]["gate_success"]["rate"]["value"])

    def test_execute_retry_is_a_new_attempt_and_pass_after_fail_is_one_of_two(self):
        self.write()
        self.write(event("phase_start", "s", run="x1", clock=clock()), snap=False)
        for n, result in ((1, "failed"), (2, "passed")):
            aid = f"attempt-{n}"
            self.write(event("attempt_start", f"as{n}", run="x1", attempt=aid, chunk="C1",
                             clock=clock(n)), snap=False)
            self.write(event("attempt_end", f"ae{n}", run="x1", attempt=aid, chunk="C1",
                             clock=clock(n + 1), gate_result=result, reason="gate observed",
                             evidence_refs=["execution.md#evidence"]), snap=False)
        stats = self.record()["statistics"]
        self.assertEqual(stats["chunk_attempt_count"], 2)
        self.assertEqual(stats["gate_success"]["numerator"], 1)
        self.assertEqual(stats["gate_success"]["denominator"], 2)
        self.assertEqual(stats["gate_success"]["rate"], known(0.5))
        self.assertEqual(set(stats["elapsed_seconds"]["attempts"]), {"attempt-1", "attempt-2"})

    def test_resume_of_same_observation_reuses_ids_and_new_invocation_is_new_run(self):
        self.write()
        start = event("phase_start", "s", run="x1", clock=clock())
        self.write(start, snap=False)
        attempt = event("attempt_start", "as", run="x1", attempt="a1", chunk="C1", clock=clock())
        self.write(attempt, snap=False)
        before = self.target.read_bytes()
        self.assertEqual(self.write(start, snap=False)["result"], "unchanged")
        self.assertEqual(self.write(attempt, snap=False)["result"], "unchanged")
        self.assertEqual(self.target.read_bytes(), before)
        self.write(event("phase_start", "s2", run="x2", clock=clock(9)), snap=False)
        stats = self.record()["statistics"]
        self.assertEqual(stats["phase_run_count"], 2)
        self.assertEqual(stats["executed_phase_count"], 1)

    def test_hard_interrupted_run_stays_open_without_fabricated_end(self):
        self.write()
        self.write(event("phase_start", "s", run="x1", clock=clock()), snap=False)
        self.write(event("attempt_start", "as", run="x1", attempt="a1", chunk="C1",
                         clock=clock()), snap=False)
        record = self.record()
        self.assertEqual([e["type"] for e in record["events"]], ["phase_start", "attempt_start"])
        stats = record["statistics"]
        self.assertIsNone(stats["elapsed_seconds"]["runs"]["x1"]["value"])
        self.assertTrue(stats["elapsed_seconds"]["runs"]["x1"]["reason"])
        self.assertIsNone(stats["elapsed_seconds"]["attempts"]["a1"]["value"])
        self.assertEqual(stats["gate_success"]["excluded"]["unfinished"], 1)
        self.assertIsNone(stats["gate_success"]["rate"]["value"])
        with self.assertRaises(ValueError):  # a run cannot end while an attempt is open
            tracking.apply_event(record, event(
                "phase_end", "e", run="x1", clock=clock(5), completion="incomplete",
                validation_outcome=None, reason="forced", evidence_refs=[]))

    def test_absent_usage_telemetry_is_unknown_never_zero(self):
        self.write()
        self.write(event("phase_start", "s", run="x1", clock=clock()), snap=False)
        usage = self.record()["statistics"]["usage"]
        for field in ("input_tokens", "output_tokens", "cost", "currency"):
            self.assertIsNone(usage[field]["value"], field)
            self.assertTrue(usage[field]["reason"], field)
        self.assertEqual(usage["coverage"]["observed_runs"], 0)
        self.assertEqual(usage["coverage"]["total_runs"], 1)

    def test_status_style_read_is_byte_identical_and_reads_stale_snapshot_as_data(self):
        stale = snapshot()
        stale.update(workflow_state="verified", state_reason="cached from an older run",
                     currency="stale", currency_reason="inputs changed after verification")
        stale["phases"]["verify"] = {"completion": "complete", "skip": None,
                                     "validation_outcome": "verified"}
        tracking.write_status(self.dir, "feat", stale)
        before = tree(self.root)
        result = tracking.read_status(self.dir, "feat")
        self.assertEqual(result["result"], "valid")
        # The helper reports the cached claim; it does not certify or reconcile it.
        self.assertEqual(result["record"]["snapshot"]["workflow_state"], "verified")
        self.assertEqual(result["record"]["snapshot"]["currency"], "stale")
        self.assertEqual(tree(self.root), before)

    def test_legacy_feature_without_json_reports_absent_and_creates_nothing(self):
        (Path(self.dir) / "definition.md").write_text("# legacy\n", encoding="utf-8")
        before = tree(self.root)
        result = tracking.read_status(self.dir, "feat")
        self.assertEqual(result["result"], "absent")
        self.assertIsNone(result["record"])
        self.assertEqual(tree(self.root), before)
        self.assertFalse(self.target.exists())

    def test_malformed_or_unsupported_json_is_a_limitation_and_left_untouched(self):
        for body in (b"{not json", json.dumps({"schema_version": 2}).encode()):
            with self.subTest(body=body):
                self.target.write_bytes(body)
                before = tree(self.root)
                with self.assertRaises(tracking.TrackingError):
                    tracking.read_status(self.dir, "feat")
                self.assertEqual(tree(self.root), before)

    def test_blocker_in_snapshot_is_data_the_canonical_state_must_confirm(self):
        blocked = snapshot()
        blocked.update(workflow_state="blocked", state_reason="active blocker recorded",
                       blockers=[{"id": "b1", "reason": "denied tool",
                                  "source_ref": "execution.md#blockers"}])
        tracking.write_status(self.dir, "feat", blocked)
        record = tracking.read_status(self.dir, "feat")["record"]
        self.assertEqual(record["snapshot"]["blockers"][0]["source_ref"], "execution.md#blockers")


if __name__ == "__main__":
    unittest.main()
