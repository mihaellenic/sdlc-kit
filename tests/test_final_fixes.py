"""Structural regression tests for the final review fixes (I2, M1-M7).

Wording checks only: they show the contracts, skills and templates agree, not
that an agent behaves correctly.
"""

import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from test_contracts import read, section

REPO = Path(__file__).resolve().parent.parent


def text(rel):
    return (REPO / rel).read_text(encoding="utf-8")


EVIDENCE_TEMPLATES = (
    "skills/sdlc-execute/references/execution-template.md",
    "skills/sdlc-verify/references/verification-template.md",
)


class Fingerprints(unittest.TestCase):
    def test_evidence_and_review_records_have_time_and_fingerprint(self):
        art = read("artifacts")
        for name in ("Evidence record", "Review record"):
            body = section(art, name).lower()
            self.assertIn("recorded at", body, name)
            self.assertIn("input fingerprint", body, name)

    def test_fingerprint_is_required_when_dirty_or_revision_unavailable(self):
        body = section(read("artifacts"), "Evidence record").lower()
        self.assertRegex(body, r"input fingerprint[^\n]*(dirty|uncommitted)[^\n]*(revision|unavailable)")
        self.assertIn("dependency scope", body)
        self.assertRegex(body, r"content hash|diff digest")

    def test_evidence_is_not_hashed_into_its_own_fingerprint(self):
        body = section(read("artifacts"), "Invalidation").lower()
        self.assertRegex(body, r"never[^.]*(hash|include)[^.]*(evidence|verification)[^.]*(itself|own)|"
                               r"not include[^.]*(evidence|verification)[^.]*(itself|own)")

    def test_absent_or_uncomputable_fingerprint_is_unverified_not_guessed(self):
        body = section(read("artifacts"), "Invalidation").lower()
        self.assertRegex(body, r"(absent|missing)[^.]*(uncomputable|cannot be computed)[^.]*unverified")
        self.assertIn("never guess", body)

    def test_templates_carry_recorded_at_and_fingerprint(self):
        for rel in EVIDENCE_TEMPLATES:
            body = text(rel)
            self.assertRegex(body, r"(?m)^\s*- Recorded at:", rel)
            self.assertRegex(body, r"(?m)^\s*- Input fingerprint:", rel)
        review = section(text(EVIDENCE_TEMPLATES[1]), "Risk-specific review").lower()
        self.assertIn("recorded at", review)
        self.assertIn("input fingerprint", review)

    def test_verify_and_status_compare_fingerprints(self):
        for rel in ("skills/sdlc-verify/SKILL.md", "skills/sdlc-status/SKILL.md"):
            body = text(rel).lower()
            self.assertIn("fingerprint", body, rel)
            self.assertRegex(body, r"(absent|missing)[^.]*(uncomputable|cannot be computed)?[^.]*unverified", rel)

    def test_execute_records_relevant_content_fingerprint(self):
        self.assertIn("fingerprint", text("skills/sdlc-execute/SKILL.md").lower())

    def test_verify_template_current_column_explains_fingerprint(self):
        self.assertIn("fingerprint", text(EVIDENCE_TEMPLATES[1]).lower().split("## evidence")[0])


class MinorWording(unittest.TestCase):
    def test_m1_status_no_write_has_requested_report_exception(self):
        line = [l for l in text("skills/sdlc-status/SKILL.md").splitlines()
                if "read-only" in l][0]
        self.assertRegex(line, r"unless the user explicitly requests a report file")

    def test_m2_verified_definition_includes_review_gate(self):
        life = read("lifecycle")
        states = section(life, "Workflow states")
        verified = [l for l in states.splitlines() if l.startswith("- `verified`")][0]
        self.assertRegex(verified.lower(), r"high risk[^.]*review gate")
        prec = [l for l in section(life, "State precedence").splitlines() if "`verified` requires" in l][0]
        self.assertRegex(prec.lower(), r"high risk[^.]*review gate")

    def test_m3_skipped_planning_pre_execution_state(self):
        body = section(read("lifecycle"), "Workflow states").lower()
        self.assertRegex(body, r"both skips[^.]*no execution[^.]*`planned`")

    def test_m4_approval_provenance_is_explicit_and_recorded(self):
        art = read("artifacts")
        body = section(art, "Approval").lower()
        for word in ("explicit", "date", "source", "not approval"):
            self.assertIn(word, body)
        self.assertRegex(body, r"(prose|repository text|tool output)[^.]*not (an )?(approval|authorization)")
        self.assertIn("approval", section(art, "Artifact metadata").lower())
        for rel in ("skills/sdlc-define/references/definition-template.md",
                    "skills/sdlc-strategize/references/strategy-template.md"):
            self.assertRegex(text(rel), r"(?m)^- Approval:", rel)
        self.assertRegex(section(art, "Evidence record").lower(), r"recorded approval")

    def test_m5_file_content_requirements_may_use_observed_content(self):
        body = text("skills/sdlc-verify/SKILL.md").lower()
        self.assertRegex(body, r"unless the requirement is about file content")

    def test_m6_verified_requires_implemented_first(self):
        life = read("lifecycle")
        prec = section(life, "State precedence").lower()
        self.assertRegex(prec, r"`verified` requires[^.]*`implemented`")
        verify = text("skills/sdlc-verify/SKILL.md").lower()
        self.assertRegex(verify, r"`implemented`[^.]*(first|before|prerequisite)")
        self.assertRegex(text(EVIDENCE_TEMPLATES[1]).lower(), r"implemented first|requires `?implemented")

    def test_m7_claude_personal_check_names_each_skill_not_a_glob(self):
        body = text("adapters/claude-code.md")
        self.assertRegex(body, r"test ! -e ~/\.claude/skills/sdlc-define")
        self.assertNotRegex(body, r"test ! -e [^`\n]*sdlc-\*")
        self.assertIn("a literal glob", body.lower())

    def test_m8_validator_documents_limits(self):
        doc = text("scripts/validate_kit.py").split('"""')[1].lower()
        for word in ("fragment", "known limits", "prohibited-term"):
            self.assertIn(word, doc)

    def test_m9_integration_results_flag_ephemeral_fixtures(self):
        body = text("tests/results/integration.md").lower()
        self.assertIn("ephemeral", body)
        self.assertIn("post-fix", body)


if __name__ == "__main__":
    unittest.main()
