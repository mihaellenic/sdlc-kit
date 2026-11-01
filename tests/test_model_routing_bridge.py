"""Workflow wiring checks; live behavior is an opt-in SDLC smoke run."""

from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parent.parent


class RoutingBridgeContract(unittest.TestCase):
    def read(self, path):
        return (ROOT / path).read_text()

    def test_contract_requires_preflight_and_specific_model_authorization(self):
        text = self.read("contracts/model-selection.md")
        for phrase in ("## Delegated selection", "exact available model IDs",
                       "mode and model authorization", "approved mapping",
                       "explicit model request", "only the missing authorization"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_contract_requires_explicit_dispatch_and_safe_escalation(self):
        text = self.read("contracts/model-selection.md")
        for phrase in ("native model override", "each attempt", "next tier",
                       "stop for authorization", "never silently substitute"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_contract_separates_runtime_identity_from_chunk_gate(self):
        text = self.read("contracts/model-selection.md")
        for phrase in ("completed assistant", "requested model", "observed model",
                       "delegate session", "separate from the chunk gate",
                       "approved fallback", "Missing or mismatched"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_skill_invokes_preflight_before_dispatch_and_checks_after(self):
        text = self.read("skills/sdlc-execute/SKILL.md")
        preflight = text.index("**Choose the execution mode.**")
        dispatch = text.index("**Implement bounded chunks.**")
        self.assertIn("#delegated-selection", text[preflight:dispatch])
        self.assertIn("approved mapping", text[dispatch:])
        self.assertIn("native model override", text[dispatch:])
        self.assertIn("runtime model evidence", text[dispatch:])

    def test_template_records_mapping_and_per_attempt_model_evidence(self):
        text = self.read("skills/sdlc-execute/references/execution-template.md")
        metadata, chunks = text.split("## Chunks", 1)
        self.assertIn("- Model mapping:", metadata)
        self.assertIn("authorization", metadata)
        for field in ("- Requested model:", "- Observed model:",
                      "- Delegate session:", "- Selection evidence:"):
            self.assertIn(field, chunks)


if __name__ == "__main__":
    unittest.main()
