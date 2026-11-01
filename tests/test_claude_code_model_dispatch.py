"""Claude Code adapter: delegated model selection procedure and three-tier mapping.

Wording and structure checks; live behavior is the opt-in SDLC smoke run.
"""

from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parent.parent
IDS = ("claude-haiku-5-5", "claude-sonnet-5-5", "claude-opus-5-5")


def model_selection():
    text = (ROOT / "adapters" / "claude-code.md").read_text()
    match = re.search(r"(?ms)^## Model selection\s*$(.*?)(?=^## )", text)
    assert match, "missing Model selection section"
    return match.group(1)


def procedure():
    body = model_selection()
    match = re.search(r"(?ms)^### Applying a tier to a delegate\s*$(.*?)(?=^#{2,3} |\Z)", body)
    assert match, "missing Applying a tier to a delegate subsection"
    return match.group(1)


class ClaudeCodeProcedure(unittest.TestCase):
    def test_procedure_links_the_portable_section(self):
        self.assertIn("../contracts/model-selection.md#delegated-selection", procedure())

    def test_procedure_resolves_a_tier_to_an_exact_id_with_explicit_request(self):
        text = procedure()
        for phrase in ("exact", "alias", "explicit model request",
                       "generic delegation approval", "approved mapping"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_procedure_passes_the_model_argument_and_discloses_fallback(self):
        text = procedure()
        for phrase in ("`model` argument", "omitted", "inherits", "not applied",
                       "never silently substitute"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_procedure_reads_transcript_evidence_in_place(self):
        text = procedure()
        for phrase in ("transcript", "in place", "hash", "`message.model`",
                       "`requestedModel`", "meta.json", "every assistant turn"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_procedure_keeps_model_evidence_apart_from_the_chunk_gate(self):
        text = procedure()
        self.assertIn("apart from the chunk gate", text)
        self.assertIn("delegate's own report is not evidence", text)


class ClaudeCodeMapping(unittest.TestCase):
    def test_three_tier_example_mapping_names_each_exact_id(self):
        body = model_selection()
        for tier, family, model in (("frontier", "opus", IDS[2]),
                                    ("standard", "sonnet", IDS[1]),
                                    ("low-cost", "haiku", IDS[0])):
            with self.subTest(tier=tier):
                self.assertRegex(body, rf"{family}[^.\n]*`{tier}`[^.\n]*`{model}`|"
                                       rf"`{tier}`[^.\n]*{family}[^.\n]*`{model}`")

    def test_evidence_is_dated_and_limited(self):
        text = procedure()
        self.assertIn("2026-11-01", text)
        self.assertRegex(text.lower(), r"not a guarantee|does not (show|cover|prove)")

    def test_historical_user_supplied_note_is_kept(self):
        body = model_selection().lower()
        self.assertRegex(body, r"user-supplied[^.]*not checked[^.]*2026-10-31")

    def test_model_ids_stay_out_of_portable_files(self):
        for folder in ("contracts", "skills"):
            for path in (ROOT / folder).rglob("*"):
                if path.is_file() and path.suffix in {".md", ".py"}:
                    text = path.read_text()
                    for model in IDS:
                        with self.subTest(path=str(path.relative_to(ROOT)), model=model):
                            self.assertNotIn(model, text)


if __name__ == "__main__":
    unittest.main()
