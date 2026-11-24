"""Structural regression checks for the lean workflow, not harness compliance."""

from pathlib import Path
import tempfile
import unittest

from test_contracts import read, section
from test_validate_kit import build_valid, validate_kit

ROOT = Path(__file__).resolve().parent.parent
PHASES = ("define", "assess", "strategize", "execute", "verify", "status")


class LeanWorkflow(unittest.TestCase):
    def test_distributed_instructions_have_no_model_routing(self):
        paths = [ROOT / "README.md"]
        for folder in ("skills", "contracts", "adapters"):
            paths.extend((ROOT / folder).rglob("*.md"))
        for path in paths:
            with self.subTest(path=path.relative_to(ROOT)):
                self.assertNotRegex(path.read_text(),
                                    r"model-selection\.md|Model tier|Model mapping|"
                                    r"Selection evidence|## Model selection|"
                                    r"Choose the execution mode")
        self.assertFalse((ROOT / "contracts/model-selection.md").exists())

    def test_validator_requires_only_core_contracts(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            build_valid(root)
            (root / "contracts/model-selection.md").unlink(missing_ok=True)
            self.assertEqual(validate_kit.validate(root), [])

    def test_phase_instructions_fit_a_word_budget(self):
        words = sum(len((ROOT / f"skills/sdlc-{phase}/SKILL.md").read_text().split())
                    for phase in PHASES)
        self.assertLessEqual(words, 3000)

    def test_complexity_and_risk_still_control_phase_routing(self):
        routing = section(read("lifecycle"), "Routing")
        for row in ("| low | trivial | skip | skip | standard |",
                    "| low | simple | required | skip | standard |",
                    "| medium | any | required | required | standard |",
                    "| high | any | required | required | risk-specific review |"):
            self.assertIn(row, routing)
        for phase in ("define", "assess"):
            text = (ROOT / f"skills/sdlc-{phase}/SKILL.md").read_text().lower()
            for word in ("complexity", "risk", "reason", "routing"):
                self.assertIn(word, text)

    def test_automatic_tracking_is_required_by_every_recording_phase(self):
        for phase in PHASES[:-1]:
            text = (ROOT / f"skills/sdlc-{phase}/SKILL.md").read_text()
            with self.subTest(phase=phase):
                self.assertIn("automatically record", text.lower())
                self.assertIn("status-tracking.md", text)
                self.assertIn("tracking-write-exception", text)
        body = section(read("lifecycle"), "Tracking write exception")
        for phrase in ("phase start", "phase end", "chunk-attempt", "hard interruption",
                       "single-writer", "atomic replacement", "canonical artifacts first"):
            self.assertIn(phrase, body)

    def test_harness_controls_orchestration_not_workflow_policy(self):
        body = section(read("lifecycle"), "Harness boundary").lower()
        for word in ("model", "delegation", "retry", "permissions", "gate", "evidence"):
            self.assertIn(word, body)
        self.assertIn("delegate's claim is not evidence", body)

    def test_usage_observations_survive_model_routing_removal(self):
        body = section(read("artifacts"), "Feature status tracking")
        for field in ("actual_model_id", "input_tokens", "output_tokens", "cost"):
            self.assertIn(field, body)
        guide = (ROOT / "skills/sdlc-status/references/status-tracking.md").read_text()
        self.assertIn("## Recording the model", guide)
        self.assertRegex(guide, r"(?i)never.*estimate")

    def test_assessment_names_checks_without_claiming_validation(self):
        text = (ROOT / "skills/sdlc-assess/SKILL.md").read_text()
        self.assertIn("Do not run them to claim results", text)
        self.assertIn("never simulate output or claim it passed", text)

    def test_numbered_tracking_procedure_is_not_required(self):
        guide = (ROOT / "skills/sdlc-status/references/status-tracking.md").read_text()
        self.assertNotIn("## Automatic phase recording", guide)


if __name__ == "__main__":
    unittest.main()
