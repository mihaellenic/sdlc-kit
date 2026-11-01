"""Structural tests for the model-selection contract and its references.

Wording checks only: they show the contract, skills, templates, and adapters
agree, not that an agent behaves correctly. Behavior is specified in
tests/scenarios.md and has not been run against a harness.
"""

import re
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import test_validate_kit as kit  # noqa: E402

REPO = Path(__file__).resolve().parent.parent
CONTRACT = REPO / "contracts" / "model-selection.md"
SKILLS = sorted((REPO / "skills").glob("sdlc-*"))
TEMPLATES = [
    "sdlc-define/references/definition-template.md",
    "sdlc-assess/references/assessment-template.md",
    "sdlc-strategize/references/strategy-template.md",
    "sdlc-execute/references/execution-template.md",
    "sdlc-verify/references/verification-template.md",
]
ADAPTERS = ["generic", "opencode", "claude-code", "codex"]
FAMILIES = re.compile(r"(?i)\b(?:opus|sonnet|haiku|astra|sol|luna|gpt)\b")


def contract():
    return CONTRACT.read_text(encoding="utf-8")


class ModelSelectionContract(unittest.TestCase):
    def test_defines_three_tiers_and_names_no_model(self):
        text = contract()
        for tier in ("frontier", "standard", "low-cost"):
            self.assertIn(f"`{tier}`", text)
        self.assertIsNone(FAMILIES.search(text))

    def test_map_covers_every_phase_and_the_bump(self):
        text = contract().lower()
        for task in ("strategize", "define", "assess", "final integration",
                     "verify", "status", "execute", "unit tests", "lint"):
            self.assertIn(task, text)
        self.assertRegex(text, r"complexity `complex`, or risk `high` or `unknown`")
        self.assertRegex(text, r"not listed\s*\| `frontier`")

    def test_risk_override_and_micro_task_rules(self):
        text = contract().lower()
        self.assertRegex(text, r"high-risk and unknown-risk work always recommends `frontier`")
        self.assertRegex(text, r"atomic task that has a stated interface and a named validation gate")
        self.assertIn("steps up to `standard`", text)

    def test_router_is_a_step_with_three_outputs(self):
        text = contract().lower()
        self.assertIn("not a skill", text)
        for output in ("the tier", "a one-line reason", "the signals used"):
            self.assertIn(output, text)
        self.assertFalse((REPO / "skills" / "sdlc-route").exists())

    def test_escalation_limits_and_gate_rules(self):
        text = contract()
        self.assertRegex(text, r"`low-cost` \| 3 \|")
        self.assertRegex(text, r"`standard` \| 2 \|")
        self.assertRegex(text, r"`frontier` \| 1 \| stop and ask the user")
        lower = text.lower()
        self.assertIn("recorded in `execution.md`", lower)
        self.assertIn("a retry within a gate does not pass the gate", lower)
        self.assertIn("never weakens, skips, or deletes a test or a gate", lower)
        self.assertIn("active blocker", lower)

    def test_recommendations_are_advisory(self):
        lower = contract().lower()
        self.assertIn("advisory", lower)
        self.assertIn("recommendation never switches a model", lower)
        self.assertIn("never authorizes delegation", lower)
        self.assertIn("runs even when the harness cannot select models", lower)
        self.assertIn("`not applied`", lower)


class ModelTierRecording(unittest.TestCase):
    def test_artifact_contract_lists_model_tier(self):
        text = (REPO / "contracts" / "artifacts.md").read_text(encoding="utf-8")
        self.assertIn("- model tier", text)

    def test_every_artifact_template_carries_the_field(self):
        for rel in TEMPLATES:
            text = (REPO / "skills" / rel).read_text(encoding="utf-8")
            self.assertRegex(text, r"(?m)^- Model tier:", rel)

    def test_chunk_blocks_carry_per_chunk_fields(self):
        for rel in TEMPLATES[2:4]:
            text = (REPO / "skills" / rel).read_text(encoding="utf-8")
            chunk = text.split("### C<n>")[1]
            self.assertIn("- Model tier:", chunk, rel)
        execution = (REPO / "skills" / TEMPLATES[3]).read_text(encoding="utf-8")
        chunk = execution.split("### C<n>")[1]
        self.assertIn("- Attempts:", chunk)
        self.assertIn("- Escalations:", chunk)

    def test_every_skill_report_names_the_tier_line(self):
        self.assertEqual(len(SKILLS), 6)
        for skill in SKILLS:
            text = (skill / "SKILL.md").read_text(encoding="utf-8")
            self.assertIn("`Model tier` line", text, skill.name)
            self.assertIn("contracts/model-selection.md", text, skill.name)

    def test_status_template_carries_the_tier_line(self):
        text = (REPO / "skills" / "sdlc-status" / "references" /
                "status-template.md").read_text(encoding="utf-8")
        self.assertIn("- Model tier:", text)

    def test_execute_skill_states_retry_and_no_weakening(self):
        text = (REPO / "skills" / "sdlc-execute" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("A retry within a gate does not pass it", text)
        self.assertIn("escalation never weakens, skips, or deletes a test or gate", text)


class AdapterModelSelection(unittest.TestCase):
    def body(self, name):
        text = (REPO / "adapters" / f"{name}.md").read_text(encoding="utf-8")
        match = re.search(r"(?ms)^## Model selection\s*$(.*?)(?=^## )", text)
        self.assertIsNotNone(match, f"{name}: missing Model selection section")
        return match.group(1)

    def test_every_adapter_states_advisory_fallback_and_examples(self):
        for name in ADAPTERS:
            body = self.body(name).lower()
            self.assertIn("advisory", body, name)
            self.assertIn("router runs even when", body, name)
            self.assertIn("not applied", body, name)
            self.assertIn("examples that may go stale", body, name)

    def test_family_labels(self):
        anthropic = ("claude-code", "opencode", "generic")
        gpt = ("codex", "opencode", "generic")
        for name in anthropic:
            body = self.body(name)
            for family in ("opus", "sonnet", "haiku"):
                self.assertIn(family, body, name)
            self.assertIn("2026-10-31", body, name)
        for name in gpt:
            body = self.body(name)
            for family in ("astra", "sol", "luna"):
                self.assertIn(family, body, name)
            self.assertIn("user-supplied, not checked", body.lower(), name)
            self.assertIn("2026-10-31", body, name)
            self.assertNotRegex(body.lower(), r"astra[^.]*checked on", name)


class ValidatorRequiresContract(unittest.TestCase):
    def test_validator_reports_a_missing_contract(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "kit"
            root.mkdir()
            kit.build_valid(root)
            self.assertEqual(kit.validate_kit.validate(root), [])
            (root / "contracts" / "model-selection.md").unlink()
            self.assertIn("contracts/model-selection.md: missing required file",
                          kit.validate_kit.validate(root))

    def test_repository_is_valid(self):
        self.assertEqual(kit.validate_kit.validate(REPO), [])


class ScenarioCoverage(unittest.TestCase):
    def test_model_tier_scenarios_present(self):
        text = (REPO / "tests" / "scenarios.md").read_text(encoding="utf-8")
        for title in (
            "Model tier recommendation for frontier, standard, and low-cost work",
            "High-risk and unknown-risk override",
            "Non-atomic task refused low-cost",
            "Escalation after failed gates",
        ):
            self.assertRegex(text, rf"(?m)^## {re.escape(title)}\s*$")


if __name__ == "__main__":
    unittest.main()
