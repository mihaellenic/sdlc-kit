"""Focused regression tests for contradictions found in the final lifecycle review.

Structural checks only: they show the wording agrees across files, not that an
agent behaves correctly (see tests/results/integration.md for behavioral runs).
"""

import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from test_contracts import read, section, phase_fields

REPO = Path(__file__).resolve().parent.parent
SKILLS = REPO / "skills"


def text(rel):
    return (REPO / rel).read_text(encoding="utf-8")


class IntegrationFixes(unittest.TestCase):
    def test_execution_template_records_workflow_state(self):
        body = text("skills/sdlc-execute/references/execution-template.md")
        self.assertRegex(
            body,
            r"(?m)^- Workflow state: .*executing.*blocked.*implemented",
        )
        self.assertNotRegex(
            re.search(r"(?m)^- Workflow state:.*$", body).group(0), r"\bverified\b"
        )

    def test_evidence_outcome_is_distinct_from_workflow_verified(self):
        lifecycle = read("lifecycle")
        body = section(lifecycle, "Separate fields").lower()
        self.assertRegex(
            body,
            r"evidence outcome[^.]*`verified`[^.]*(does not|never)[^.]*workflow state",
        )
        artifacts = section(read("artifacts"), "Evidence record").lower()
        self.assertIn("workflow state", artifacts)

    def test_draft_definition_allows_unknown_values_without_shortcut(self):
        body = section(read("lifecycle"), "Unresolved definitions").lower()
        self.assertIn("`unknown`", body)
        self.assertIn("`undecided`", body)
        self.assertIn("shortcut", body)
        template = text("skills/sdlc-define/references/definition-template.md")
        self.assertRegex(template, r"(?m)^- Risk: .*unknown")
        self.assertRegex(template, r"(?m)^- Complexity: .*undecided")

    def test_stop_clarification_is_unambiguous(self):
        for body in (
            section(read("lifecycle"), "Unresolved definitions"),
            text("skills/sdlc-define/SKILL.md"),
        ):
            self.assertNotIn("stop clarif", body.lower())
            self.assertRegex(body.lower(), r"wait for the user|ask no further")

    def test_status_read_only_default_allows_explicit_report_file(self):
        status = phase_fields("status")
        self.assertTrue(status["Read-only"].lower().startswith("yes"))
        self.assertRegex(
            status["Read-only"].lower(),
            r"unless the user explicitly requests",
        )
        self.assertNotRegex(status["Read-only"], r"^yes\. Modifies nothing\.$")

    def test_active_blocker_outranks_failed_review_state(self):
        body = section(read("lifecycle"), "Risk-specific review gate").lower()
        self.assertIn("active blocker", body)
        self.assertIn("`blocked`", body)

    def test_standard_review_is_defined_once(self):
        lifecycle = read("lifecycle")
        body = section(lifecycle, "Standard review").lower()
        for word in ("current evidence", "every requirement", "no risk-specific"):
            self.assertIn(word, body)
        # Defined in lifecycle only; the other contracts do not redefine it.
        self.assertNotRegex(read("artifacts"), r"(?m)^#+ Standard review")
        self.assertNotRegex(read("safety"), r"(?m)^#+ Standard review")

    def test_partially_complete_chunks_are_executing_in_status(self):
        body = text("skills/sdlc-status/SKILL.md").lower()
        self.assertRegex(body, r"partially complete[^.]*`executing`")


if __name__ == "__main__":
    unittest.main()
