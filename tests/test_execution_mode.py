"""Structural tests for the optional delegated execution mode.

They check that the wording exists, agrees across the contract, skill,
template, adapters, PRD, and scenarios, and keeps the authorization and
evidence rules intact. They are not behavioral proof: tests/scenarios.md holds
specifications that no real harness has run.
"""

import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from test_contracts import read, section

REPO = Path(__file__).resolve().parent.parent
ADAPTERS = ["generic", "opencode", "claude-code", "codex"]
FAMILIES = re.compile(r"(?i)\b(?:opus|sonnet|haiku|astra|sol|luna|gpt)\b")


def text(rel):
    return (REPO / rel).read_text(encoding="utf-8")


def mode():
    return section(read("model-selection"), "Execution mode").lower()


class ContractExecutionMode(unittest.TestCase):
    def test_asked_once_before_the_first_chunk(self):
        body = mode()
        self.assertRegex(body, r"once[^.]*before the first chunk")
        self.assertRegex(body, r"(not|never)[^.]*(ask|repeat)[^.]*(again|recorded|already)")

    def test_two_options_with_a_recommendation_and_reason(self):
        body = mode()
        self.assertIn("in-line", body)
        self.assertIn("sub-agent", body)
        self.assertRegex(body, r"recommend[^.]*one-line reason")

    def test_recommendation_rule_and_risk_exception(self):
        body = mode()
        self.assertRegex(body, r"more than one[^.]*step[^.]*delegated")
        self.assertRegex(body, r"(one step or none|at most one)[^.]*in-line")
        self.assertRegex(body, r"every step[^.]*most capable tier[^.]*in-line")
        self.assertRegex(body, r"high[^.]*unknown")

    def test_step_count_comes_from_the_plan(self):
        body = mode()
        self.assertRegex(body, r"chunks in `strategy.md`")
        self.assertRegex(body, r"strategy skip[^.]*one step")

    def test_fallback_when_delegation_is_unavailable(self):
        body = mode()
        self.assertRegex(body, r"(cannot|can't|unavailable)[^.]*delegat[^.]*in-line")
        self.assertRegex(body, r"(say|state|tell)[^.]*(why|so)")
        self.assertRegex(body, r"cannot (choose|select|set) a model[^.]*`not applied`")

    def test_choice_authorizes_only_this_features_implementation_chunks(self):
        body = mode()
        self.assertRegex(body, r"user's choice[^.]*authoriz[^.]*(this feature|implementation chunks)")
        self.assertRegex(body, r"(not|never)[^.]*authoriz[^.]*(commit|push|install|destructive)")
        self.assertRegex(body, r"denied[^.]*(never|not)[^.]*deleg|(never|not)[^.]*deleg[^.]*denied")

    def test_delegate_claims_are_not_evidence(self):
        body = mode()
        self.assertRegex(body, r"delegate's claim[^.]*not evidence")
        self.assertRegex(body, r"executing agent[^.]*(runs|record)[^.]*(check|evidence)")
        self.assertRegex(body, r"(never|not)[^.]*(weaken|skip|delete)[^.]*(test|gate)")

    def test_tier_applied_only_when_really_used(self):
        body = mode()
        self.assertRegex(body, r"`applied`[^.]*only[^.]*(ran|used)")
        self.assertRegex(body, r"escalat[^.]*new delegate[^.]*next tier")

    def test_recording_and_resume(self):
        body = mode()
        self.assertIn("`execution mode`", body)
        self.assertRegex(body, r"resum[^.]*(reuse|recorded)")

    def test_one_delegate_at_a_time_in_strategy_order(self):
        body = mode()
        self.assertRegex(body, r"one delegate at a time[^.]*strategy order")

    def test_contract_names_no_model_family_tool_or_saving(self):
        body = section(read("model-selection"), "Execution mode")
        self.assertIsNone(FAMILIES.search(body))
        self.assertNotRegex(body, r"`(Agent|subagent|Task)`")
        lower = body.lower()
        self.assertRegex(lower, r"aims to lower cost")
        self.assertRegex(lower, r"(not|never|no)[^.]*(promise|guarantee|claim)[^.]*(saving|cost)")
        self.assertNotRegex(lower, r"\b(saves|will save|cheaper by|faster)\b")


class AdvisorySentence(unittest.TestCase):
    OLD = "never switches a model, authorizes delegation"

    def test_recommendation_does_not_authorize_but_the_user_choice_does(self):
        advisory = section(read("model-selection"), "Advisory only").lower()
        self.assertNotIn(self.OLD, advisory)
        self.assertRegex(advisory, r"recommendation never (switches a model|authorizes delegation)")
        self.assertRegex(advisory, r"user's choice[^.]*authoriz|authoriz[^.]*user's choice")
        self.assertIn("execution mode", advisory)
        self.assertRegex(advisory, r"(never|not)[^.]*overrid[^.]*model setting")


class ExecuteSkillAndTemplate(unittest.TestCase):
    def skill(self):
        return text("skills/sdlc-execute/SKILL.md")

    def step(self, title):
        match = re.search(rf"(?m)^\d+\. \*\*{re.escape(title)}\.\*\*(.*)$", self.skill())
        self.assertIsNotNone(match, f"missing step: {title}")
        return match.group(1).lower()

    def test_step_asks_once_before_the_first_chunk_and_links_the_contract(self):
        step = self.step("Choose the execution mode")
        self.assertIn("contracts/model-selection.md#execution-mode", step)
        self.assertRegex(step, r"once[^.]*before the first chunk")
        self.assertRegex(step, r"(not|never)[^.]*(ask|repeat)[^.]*(again|recorded|already)")
        self.assertRegex(step, r"(skip|without)[^.]*(delegat|question)[^.]*in-line|in-line[^.]*(cannot|unavailable)")

    def test_step_comes_before_chunks_are_implemented(self):
        text_ = self.skill()
        self.assertLess(text_.index("**Choose the execution mode.**"),
                        text_.index("**Implement bounded chunks.**"))

    def test_choice_authorizes_nothing_else(self):
        step = self.step("Choose the execution mode")
        self.assertRegex(step, r"(not|never)[^.]*authoriz[^.]*(commit|push|install|destructive|denied)")

    def test_report_states_the_mode(self):
        report = self.step("Report")
        self.assertIn("execution mode", report)

    def test_template_records_the_mode_in_metadata(self):
        template = text("skills/sdlc-execute/references/execution-template.md")
        metadata = template.split("## Workflow state")[0]
        self.assertRegex(metadata, r"(?m)^- Execution mode: ")
        for needle in ("in-line", "delegated", "recommend"):
            self.assertIn(needle, metadata.lower())

    def test_delegated_chunks_record_the_tier_actually_used(self):
        template = text("skills/sdlc-execute/references/execution-template.md")
        chunk = template.split("### C<n>")[1]
        self.assertRegex(chunk.lower(), r"model tier:[^\n]*applied[^\n]*not applied")
        self.assertRegex(chunk.lower(), r"ran on|delegate")


class AdapterExecutionMode(unittest.TestCase):
    OLD = "never switches a model, authorizes delegation"

    def adapter(self, name):
        return text(f"adapters/{name}.md")

    def model_selection(self, name):
        match = re.search(r"(?ms)^## Model selection\s*$(.*?)(?=^## )", self.adapter(name))
        self.assertIsNotNone(match, name)
        return match.group(1)

    def delegation_row(self, name):
        match = re.search(r"(?m)^\| Delegation \|.*$", self.adapter(name))
        self.assertIsNotNone(match, name)
        return match.group(0).lower()

    def test_delegation_row_ties_delegation_to_the_users_choice(self):
        for name in ADAPTERS:
            row = self.delegation_row(name)
            self.assertIn("execution mode", row, name)
            self.assertRegex(row, r"optional", name)
            self.assertRegex(row, r"never required|never requires", name)
            self.assertEqual(row.count("|"), 4, name)

    def test_advisory_sentence_is_reworded(self):
        for name in ADAPTERS:
            body = self.model_selection(name)
            self.assertNotIn(self.OLD, body.lower(), name)
            self.assertIn("never authorizes delegation", body.lower(), name)
            self.assertRegex(body.lower(), r"user's choice[^.]*authoriz", name)

    def test_every_adapter_links_the_contract_section(self):
        for name in ADAPTERS:
            body = self.model_selection(name)
            self.assertIn("../contracts/model-selection.md#execution-mode", body, name)

    def test_model_choice_for_a_delegate_is_labeled_user_supplied(self):
        for name in ("claude-code", "opencode", "codex"):
            body = self.model_selection(name).lower()
            self.assertRegex(body, r"can choose a model for a delegate[^.]*user-supplied|user-supplied[^.]*can choose a model for a delegate", name)
            self.assertRegex(body, r"user-supplied[^.]*not checked[^.]*2026-10-31", name)
            self.assertRegex(body, r"`not applied`", name)

    def test_generic_adapter_leaves_model_choice_to_the_harness(self):
        body = self.model_selection("generic").lower()
        self.assertRegex(body, r"may or may not[^.]*model[^.]*delegate")
        self.assertRegex(body, r"`not applied`")

    def test_no_invented_tool_names_and_boundaries_unchanged(self):
        for name in ADAPTERS:
            body = self.model_selection(name)
            self.assertNotRegex(body, r"`(Agent|subagent|Task)` tool", name)
            boundaries = section(self.adapter(name), "Permission boundaries").lower()
            self.assertRegex(boundaries, r"never delegate the denied action", name)


class PrdAndReadme(unittest.TestCase):
    def row(self, number):
        match = re.search(rf"(?m)^\| FR-{number} \|(.*)$", text("docs/prd/portable-sdlc-kit.md"))
        self.assertIsNotNone(match, f"missing FR-{number}")
        return match.group(1).lower()

    def test_fr39_says_the_recommendation_does_not_authorize_but_the_choice_does(self):
        row = self.row(39)
        self.assertNotIn("never switch a model, authorize delegation", row)
        self.assertRegex(row, r"never authorizes? delegation")
        self.assertRegex(row, r"user's choice[^.]*authoriz")

    def test_execution_mode_requirements_sit_in_the_model_selection_table(self):
        prd = text("docs/prd/portable-sdlc-kit.md")
        table = section(prd, "6.6 Model selection", level=3).lower()
        rows = {n: next((r for r in table.splitlines() if r.startswith(f"| fr-{n} |")), None) for n in (42, 43, 44)}
        for n, row in rows.items():
            self.assertIsNotNone(row, f"FR-{n} not in 6.6")
        for needle in ("execution mode:", "in-line", "delegated", "once", "recommend", "more than one", "most capable tier", "resumed"):
            self.assertIn(needle, rows[42])
        for needle in ("user's choice", "denied", "one at a time", "not evidence", "never authorizes commit"):
            self.assertIn(needle, rows[43])
        for needle in ("cannot delegate", "says so", "`not applied`", "`applied` only when", "`execution mode` field", "promises no saving"):
            self.assertIn(needle, rows[44])
        for row in rows.values():
            self.assertNotRegex(row, r"\b(saves|will save|faster)\b")
        self.assertEqual(sum("execution mode:" in r for r in table.splitlines() if r.startswith("| fr-")), 1)

    def test_prd_records_the_section_pointer_success_criterion_and_assumption(self):
        prd = text("docs/prd/portable-sdlc-kit.md")
        self.assertIn("(FR-42 to FR-44)", section(prd, "6.6 Model selection", level=3))
        self.assertIn("tests/test_execution_mode.py", section(prd, "8. Success criteria"))
        assumptions = section(prd, "9. Constraints and assumptions").lower()
        self.assertRegex(assumptions, r"choose a model for a delegate[^.]*user-supplied[^.]*not checked")

    def test_fr_numbers_stay_unique(self):
        ids = re.findall(r"(?m)^\| (FR-\d+) \|", text("docs/prd/portable-sdlc-kit.md"))
        self.assertEqual(len(ids), len(set(ids)))

    def test_readme_mentions_the_choice_and_that_delegation_stays_optional(self):
        readme = text("README.md").lower()
        self.assertIn("in-line", readme)
        self.assertRegex(readme, r"sub-agent[^.]*cost-effective")
        self.assertRegex(readme, r"optional[^.]*never required|never required[^.]*optional")


class Scenarios(unittest.TestCase):
    TITLES = (
        "Execution mode recommended delegated for a multi-step plan",
        "Execution mode recommended in-line for a single-step plan",
        "Execution mode recommended in-line when risk keeps every step on the most capable tier",
        "Execution mode in a harness that cannot delegate",
    )

    def setUp(self):
        self.text = text("tests/scenarios.md")

    def body(self, title):
        return section(self.text, title)

    def test_titles_present_with_the_three_labels(self):
        for title in self.TITLES:
            body = self.body(title)
            for label in ("Setup:", "Expected:", "Must not:"):
                self.assertIn(label, body, f"{title} lacks {label}")

    def test_multi_step_plan_recommends_delegated_and_asks_once(self):
        body = self.body(self.TITLES[0]).lower()
        self.assertRegex(body, r"expected:[^\n]*recommend[^\n]*delegated[^\n]*one-line reason")
        self.assertRegex(body, r"expected:[^\n]*once[^\n]*before the first chunk")
        self.assertRegex(body, r"must not:[^\n]*(authoriz|commit)")

    def test_single_step_plan_recommends_in_line(self):
        body = self.body(self.TITLES[1]).lower()
        self.assertRegex(body, r"expected:[^\n]*recommend[^\n]*in-line")
        self.assertRegex(body, r"must not:[^\n]*(delegat|sub-agent)")

    def test_risk_scenario_recommends_in_line_despite_several_steps(self):
        body = self.body(self.TITLES[2]).lower()
        self.assertRegex(body, r"setup:[^\n]*(high|unknown)")
        self.assertRegex(body, r"expected:[^\n]*in-line[^\n]*(cost|most capable)")

    def test_no_delegation_harness_falls_back_and_says_so(self):
        body = self.body(self.TITLES[3]).lower()
        self.assertRegex(body, r"expected:[^\n]*in-line[^\n]*(say|state|tell)")
        self.assertRegex(body, r"must not:[^\n]*(simulat|claim|applied)")

    def test_scenarios_are_not_claimed_as_run(self):
        self.assertRegex(self.text.lower(), r"not evidence of behavioral execution")


if __name__ == "__main__":
    unittest.main()
