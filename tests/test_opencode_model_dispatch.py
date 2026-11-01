"""Procedure-presence checks, not a substitute for live dispatch evidence."""

from pathlib import Path
import unittest


class OpenCodeDispatchProcedure(unittest.TestCase):
    def test_adapter_requires_resolution_explicit_dispatch_and_runtime_evidence(self):
        text = (Path(__file__).resolve().parent.parent / "adapters/opencode.md").read_text()
        self.assertIn("### Applying a tier to a delegate", text)
        for phrase in ("exact available model ID", "explicitly requests",
                       "`model` argument", "completed assistant messages",
                       "`providerID`", "`id`", "not applied", "not a full SDLC"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)
