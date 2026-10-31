"""Structural tests for the shared lifecycle contracts.

These tests check that required contract sections and declarations exist and
agree with each other. They are not behavioral proof: tests/scenarios.md holds
specifications that still need to be exercised against a real agent harness.
"""

import re
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
CONTRACTS = REPO / "contracts"
SCENARIOS = REPO / "tests" / "scenarios.md"

ARTIFACTS = [
    "definition.md",
    "assessment.md",
    "strategy.md",
    "execution.md",
    "verification.md",
]
STATES = [
    "defined", "assessed", "planned", "executing", "implemented",
    "verified", "blocked",
]
OUTCOMES = ["verified", "failed", "blocked", "unverified"]
PHASES = ["define", "assess", "strategize", "execute", "verify", "status"]
PHASE_FIELDS = [
    "Inputs", "Outputs", "Allowed skips", "Required artifacts", "Evidence",
    "Read-only", "State precedence",
]
METADATA = [
    "feature ID", "artifact version", "status", "source revision",
    "dependencies", "deliberate skips",
]
EVIDENCE = [
    "requirement ID", "command or observation", "working directory",
    "revision", "dirty-worktree", "result", "outcome", "limitation",
]
# Authoritative per-phase declarations the phase contracts must agree with.
EXPECTED = {
    "define": {"Allowed skips": "none", "Read-only": "no"},
    "assess": {"Allowed skips": "low-risk trivial", "Read-only": "source"},
    "strategize": {"Allowed skips": "low-risk trivial, low-risk simple",
                   "Read-only": "source"},
    "execute": {"Allowed skips": "none", "Read-only": "no"},
    "verify": {"Allowed skips": "none", "Read-only": "source"},
    "status": {"Allowed skips": "none", "Read-only": "yes"},
}


def read(name):
    path = CONTRACTS / f"{name}.md"
    if not path.is_file():
        raise AssertionError(f"missing contract file: contracts/{name}.md")
    return path.read_text(encoding="utf-8")


def section(text, heading, level=2):
    """Return the body under a heading up to the next heading of same or higher level."""
    marks = "#" * level
    pattern = re.compile(
        rf"^{marks} {re.escape(heading)}\s*$(.*?)(?=^#{{1,{level}}} |\Z)",
        re.MULTILINE | re.DOTALL,
    )
    match = pattern.search(text)
    if not match:
        raise AssertionError(f"missing section: {heading}")
    return match.group(1)


def phase_fields(phase):
    body = section(section(read("lifecycle"), "Phase contracts"), phase, 3)
    fields = {}
    for line in body.splitlines():
        m = re.match(r"^- ([A-Za-z -]+): (.*)$", line)
        if m:
            fields[m.group(1)] = m.group(2).strip()
    return fields


class ArtifactContract(unittest.TestCase):
    def test_canonical_artifact_names(self):
        body = section(read("artifacts"), "Canonical artifacts")
        for name in ARTIFACTS:
            self.assertIn(f"`{name}`", body)

    def test_single_feature_directory(self):
        body = section(read("artifacts"), "Feature directory")
        self.assertIn(".sdlc/<feature-id>/", body)
        self.assertRegex(body, r"(?i)never silently select")

    def test_local_workflow_files_share_storage_root(self):
        body = section(read("artifacts"), "Local workflow files")
        for phrase in (".sdlc/", "logs", "baseline", "scratch", "reports",
                       "explicit user choice"):
            self.assertIn(phrase, body)
        self.assertIn(".sdlc/_reports/", body)

    def test_storage_migration_preserves_existing_work(self):
        body = section(read("artifacts"), "Storage migration").lower()
        for phrase in ("explicit", "collision", "never overwrite", "stale"):
            self.assertIn(phrase, body)

    def test_metadata_fields(self):
        body = section(read("artifacts"), "Artifact metadata").lower()
        for field in METADATA:
            self.assertIn(field.lower(), body)

    def test_evidence_fields(self):
        body = section(read("artifacts"), "Evidence record").lower()
        for field in EVIDENCE:
            self.assertIn(field.lower(), body)

    def test_changed_inputs_invalidate_evidence(self):
        body = section(read("artifacts"), "Invalidation").lower()
        self.assertIn("invalidate", body)
        self.assertIn("re-evaluat", body)

    def test_skips_are_recorded_not_missing(self):
        body = section(read("artifacts"), "Deliberate skips").lower()
        self.assertIn("recorded", body)
        self.assertIn("not a missing prerequisite", body)


class LifecycleContract(unittest.TestCase):
    def test_workflow_states(self):
        body = section(read("lifecycle"), "Workflow states")
        for state in STATES:
            self.assertIn(f"`{state}`", body)

    def test_validation_outcomes_exactly_four(self):
        body = section(read("lifecycle"), "Validation outcomes")
        found = re.findall(r"^- `([a-z]+)`", body, re.MULTILINE)
        self.assertEqual(sorted(found), sorted(OUTCOMES))

    def test_separate_fields(self):
        body = section(read("lifecycle"), "Separate fields").lower()
        for word in ("phase completion", "skip", "validation outcome"):
            self.assertIn(word, body)

    def test_all_six_phase_contracts(self):
        for phase in PHASES:
            fields = phase_fields(phase)
            for field in PHASE_FIELDS:
                self.assertIn(field, fields, f"{phase} lacks '{field}'")
                self.assertTrue(fields[field], f"{phase} '{field}' is empty")

    def test_phase_contracts_agree_with_policy(self):
        for phase, expected in EXPECTED.items():
            fields = phase_fields(phase)
            for key, value in expected.items():
                self.assertTrue(
                    fields[key].lower().startswith(value),
                    f"{phase} '{key}' should start with '{value}'",
                )

    def test_state_precedence_identical_across_phases(self):
        values = {phase_fields(p)["State precedence"] for p in PHASES}
        self.assertEqual(len(values), 1, values)
        self.assertIn("State precedence", values.pop())

    def test_required_artifacts_name_only_canonical(self):
        for phase in PHASES:
            text = phase_fields(phase)["Required artifacts"]
            for name in re.findall(r"`([^`]+)`", text):
                self.assertIn(name, ARTIFACTS, f"{phase}: {name}")

    def test_outputs_name_canonical_artifacts(self):
        expected = {"define": "definition.md", "assess": "assessment.md",
                    "strategize": "strategy.md", "execute": "execution.md",
                    "verify": "verification.md"}
        for phase, name in expected.items():
            self.assertIn(f"`{name}`", phase_fields(phase)["Outputs"])
        self.assertRegex(phase_fields("status")["Outputs"].lower(), r"^no artifact")

    def test_allowed_skips_match_routing_table(self):
        routing = section(read("lifecycle"), "Routing")
        self.assertRegex(routing, r"(?m)^\| low \| trivial \| skip \| skip \|")
        self.assertRegex(routing, r"(?m)^\| low \| simple \| required \| skip \|")
        skippable = {p for p in PHASES
                     if not phase_fields(p)["Allowed skips"].lower().startswith("none")}
        self.assertEqual(skippable, {"assess", "strategize"})

    def test_definition_only_execution_is_explicit(self):
        body = section(read("lifecycle"), "Definition-only execution").lower()
        for word in ("low-risk", "trivial", "recorded", "definition.md"):
            self.assertIn(word, body)
        self.assertRegex(body, r"only when")

    def test_routing_and_risk_precedence(self):
        body = section(read("lifecycle"), "Routing")
        self.assertRegex(body, r"(?m)^\| low \| moderate \| required \| required \|")
        self.assertRegex(body, r"(?m)^\| low \| complex \| required \| required \|")
        self.assertRegex(body, r"(?m)^\| medium \| any \| required \| required \|")
        self.assertRegex(
            body,
            r"(?m)^\| high \| any \| required \| required \| risk-specific review \|\s*$",
        )
        for row in re.findall(r"(?m)^\| (?:low|medium) \|.*$", body):
            self.assertNotIn("risk-specific review", row)
        lower = body.lower()
        self.assertIn("risk takes precedence", lower)
        self.assertIn("only low-risk", lower)

    def test_state_precedence_rules(self):
        body = section(read("lifecycle"), "State precedence")
        items = re.findall(r"^\d+\. (.*)$", body, re.MULTILINE)
        self.assertGreaterEqual(len(items), 4)
        self.assertRegex(items[0].lower(), r"blocker")
        self.assertRegex(items[1].lower(), r"execution state")
        lower = body.lower()
        self.assertIn("`implemented` requires", lower)
        self.assertIn("`verified` requires", lower)
        self.assertIn("current evidence with outcome `verified` for every required criterion", lower)
        self.assertIn("re-evaluat", lower)

    def test_verified_requires_verified_outcome(self):
        text = read("lifecycle")
        states = section(text, "Workflow states")
        precedence = section(text, "State precedence")
        for body in (states, precedence):
            m = re.search(r"current evidence[^.\n]*every required criterion[^.\n]*", body)
            self.assertTrue(m, "verified rule missing")
            self.assertIn("outcome `verified`", m.group(0))
        self.assertRegex(precedence.lower(), r"`failed`, `blocked`, or `unverified`[^.]*(not|never)")

    def test_risk_review_has_recording_home(self):
        verify = phase_fields("verify")
        self.assertIn("risk-specific review", verify["Outputs"].lower())
        self.assertIn("risk-specific review", verify["Evidence"].lower())
        body = section(read("lifecycle"), "Risk-specific review gate").lower()
        for word in ("high", "verification.md", "outcome `verified`", "current",
                     "`unverified`", "never `verified`"):
            self.assertIn(word, body)
        record = section(read("artifacts"), "Review record").lower()
        for field in ("risk", "reviewer or method", "scope reviewed", "revision",
                      "finding", "outcome", "limitation"):
            self.assertIn(field, record)
        self.assertIn("`verified`", record)
        self.assertIn("verification.md", record)

    def test_read_only_phases_never_modify_source(self):
        for phase in ("assess", "strategize", "verify", "status"):
            self.assertNotEqual(phase_fields(phase)["Read-only"].lower()[:2], "no")


class SafetyContract(unittest.TestCase):
    def test_authorization_rules(self):
        body = section(read("safety"), "Authorization").lower()
        for word in ("commit", "publish", "install", "roll back", "configuration"):
            self.assertIn(word, body)
        self.assertIn("explicit authorization", body)

    def test_test_change_rules(self):
        body = section(read("safety"), "Test changes").lower()
        for word in ("approved requirement", "removed", "skipped", "weaken"):
            self.assertIn(word, body)

    def test_baseline_failures(self):
        body = section(read("safety"), "Baseline failures").lower()
        for word in ("visible", "changed cause", "expanded impact"):
            self.assertIn(word, body)

    def test_scope_and_unrelated_changes(self):
        body = section(read("safety"), "Scope").lower()
        self.assertIn("unrelated changes", body)
        self.assertIn("scope expansion", body)

    def test_unavailable_capabilities(self):
        body = section(read("safety"), "Unavailable capabilities").lower()
        self.assertIn("unverified", body)
        self.assertIn("never", body)
        self.assertIn("simulate", body)

    def test_outcomes_not_redefined(self):
        text = read("safety")
        self.assertNotRegex(text, r"(?m)^## Validation outcomes")
        self.assertIn("lifecycle.md", text)


class CrossContract(unittest.TestCase):
    def test_every_contract_names_single_source(self):
        for name in ("artifacts", "safety"):
            self.assertIn("lifecycle.md", read(name))

    def test_no_state_defined_outside_lifecycle(self):
        for name in ("artifacts", "safety"):
            self.assertNotRegex(read(name), r"(?m)^## Workflow states")

    def test_contracts_use_only_known_outcomes_in_outcome_fields(self):
        text = read("artifacts")
        body = section(text, "Evidence record")
        for outcome in OUTCOMES:
            self.assertIn(f"`{outcome}`", body)


class DefineSkill(unittest.TestCase):
    SKILL = REPO / "skills" / "sdlc-define" / "SKILL.md"
    TEMPLATE = REPO / "skills" / "sdlc-define" / "references" / "definition-template.md"

    def test_entry_point_frontmatter(self):
        self.assertTrue(self.SKILL.is_file(), "missing skills/sdlc-define/SKILL.md")
        text = self.SKILL.read_text(encoding="utf-8")
        m = re.match(r"---\n(.*?)\n---\n", text, re.DOTALL)
        self.assertTrue(m, "missing frontmatter")
        fields = dict(
            line.split(": ", 1) for line in m.group(1).splitlines() if ": " in line
        )
        self.assertEqual(fields.get("name"), "sdlc-define")
        self.assertTrue(fields.get("description", "").startswith("Use when"))

    def test_required_local_links_resolve(self):
        text = self.SKILL.read_text(encoding="utf-8")
        targets = re.findall(r"\]\(([^)#\s]+)", text)
        for needed in (
            "../../contracts/lifecycle.md",
            "../../contracts/artifacts.md",
            "../../contracts/safety.md",
            "references/definition-template.md",
        ):
            self.assertIn(needed, targets)
        for target in targets:
            if "://" not in target:
                self.assertTrue((self.SKILL.parent / target).resolve().exists(), target)

    def test_template_has_canonical_fields(self):
        self.assertTrue(self.TEMPLATE.is_file(), "missing definition template")
        lower = self.TEMPLATE.read_text(encoding="utf-8").lower()
        for field in METADATA + [
            "requirements", "acceptance criteria", "in scope", "out of scope",
            "assumptions", "unresolved", "complexity", "risk", "routing",
        ]:
            self.assertIn(field.lower(), lower, f"template lacks {field}")

    def test_skill_behavior_rules_stated(self):
        lower = self.SKILL.read_text(encoding="utf-8").lower()
        for phrase in ("never invent", "unresolved", "collision", "measurable"):
            self.assertIn(phrase, lower)
        self.assertNotRegex(lower, r"at most \d+ questions|maximum of \d+ questions")


class AssessSkill(unittest.TestCase):
    SKILL = REPO / "skills" / "sdlc-assess" / "SKILL.md"
    TEMPLATE = REPO / "skills" / "sdlc-assess" / "references" / "assessment-template.md"

    def _skill(self):
        self.assertTrue(self.SKILL.is_file(), "missing skills/sdlc-assess/SKILL.md")
        return self.SKILL.read_text(encoding="utf-8")

    def test_entry_point_frontmatter(self):
        text = self._skill()
        m = re.match(r"---\n(.*?)\n---\n", text, re.DOTALL)
        self.assertTrue(m, "missing frontmatter")
        fields = dict(
            line.split(": ", 1) for line in m.group(1).splitlines() if ": " in line
        )
        self.assertEqual(fields.get("name"), "sdlc-assess")
        self.assertTrue(fields.get("description", "").startswith("Use when"))

    def test_required_local_links_resolve(self):
        text = self._skill()
        targets = re.findall(r"\]\(([^)#\s]+)", text)
        for needed in (
            "../../contracts/lifecycle.md",
            "../../contracts/artifacts.md",
            "../../contracts/safety.md",
            "references/assessment-template.md",
        ):
            self.assertIn(needed, targets)
        for target in targets:
            if "://" not in target:
                self.assertTrue((self.SKILL.parent / target).resolve().exists(), target)

    def test_entry_point_is_concise(self):
        self.assertLess(len(self._skill().splitlines()), 60)

    def test_template_has_canonical_fields(self):
        self.assertTrue(self.TEMPLATE.is_file(), "missing assessment template")
        text = self.TEMPLATE.read_text(encoding="utf-8")
        lower = text.lower()
        for field in METADATA + [
            "observations", "affected areas", "impact", "risk", "complexity",
            "required checks", "routing", "unknowns", "provisional",
            "limitation",
        ]:
            self.assertIn(field.lower(), lower, f"template lacks {field}")
        self.assertRegex(text, r"(?m)^- Status: .*draft.*complete")
        self.assertRegex(text, r"(?m)^## Routing\s*$")

    def test_observation_overrides_shortcut(self):
        lower = self._skill().lower()
        for phrase in ("never invent", "observ", "override", "label",
                       "re-route", "unknown"):
            self.assertIn(phrase, lower)
        self.assertIn("lifecycle.md#routing", lower)

    def test_provisional_assessment_for_unknown_risk(self):
        lower = self._skill().lower()
        for phrase in ("provisional", "draft", "lifecycle.md#unknown-risk",
                       "lifecycle.md#unresolved-definitions"):
            self.assertIn(phrase, lower)
        self.assertRegex(lower, r"(not|never|do not)[^.\n]*(start|greenlight|approve)[^.\n]*execut")
        self.assertNotIn("standard review", lower)

    def test_discovery_without_stack_assumptions(self):
        lower = self._skill().lower()
        for phrase in ("discover", "search", "unavailable", "unverified"):
            self.assertIn(phrase, lower)
        self.assertRegex(lower, r"(not|never)[^.\n]*(simulate|claim)")

    def test_roles_are_capability_based_and_optional(self):
        text = self._skill()
        lower = text.lower()
        self.assertIn("optional", lower)
        self.assertIn("single-agent", lower)
        self.assertIn("capabilit", lower)
        self.assertNotRegex(
            lower, r"system-architect|frontend-engineer|backend-engineer|specialist agent"
        )

    def test_writes_only_assessment_and_no_source_changes(self):
        lower = self._skill().lower()
        self.assertIn("assessment.md", lower)
        self.assertRegex(lower, r"(never|do not|not)[^.\n]*(change|edit|modify)[^.\n]*source")

    def test_high_risk_requires_risk_specific_review(self):
        lower = self._skill().lower()
        self.assertIn("risk-specific review", lower)
        self.assertIn("affected risk", lower)


class StrategizeSkill(unittest.TestCase):
    SKILL = REPO / "skills" / "sdlc-strategize" / "SKILL.md"
    TEMPLATE = REPO / "skills" / "sdlc-strategize" / "references" / "strategy-template.md"

    def _skill(self):
        self.assertTrue(self.SKILL.is_file(), "missing skills/sdlc-strategize/SKILL.md")
        return self.SKILL.read_text(encoding="utf-8")

    def _template(self):
        self.assertTrue(self.TEMPLATE.is_file(), "missing strategy template")
        return self.TEMPLATE.read_text(encoding="utf-8")

    def test_entry_point_frontmatter(self):
        text = self._skill()
        m = re.match(r"---\n(.*?)\n---\n", text, re.DOTALL)
        self.assertTrue(m, "missing frontmatter")
        fields = dict(
            line.split(": ", 1) for line in m.group(1).splitlines() if ": " in line
        )
        self.assertEqual(fields.get("name"), "sdlc-strategize")
        self.assertTrue(fields.get("description", "").startswith("Use when"))

    def test_required_local_links_resolve(self):
        text = self._skill()
        targets = re.findall(r"\]\(([^)#\s]+)", text)
        for needed in (
            "../../contracts/lifecycle.md",
            "../../contracts/artifacts.md",
            "../../contracts/safety.md",
            "references/strategy-template.md",
        ):
            self.assertIn(needed, targets)
        for target in targets:
            if "://" not in target:
                self.assertTrue((self.SKILL.parent / target).resolve().exists(), target)

    def test_entry_point_is_concise(self):
        self.assertLess(len(self._skill().splitlines()), 60)

    def test_template_has_canonical_fields(self):
        text = self._template()
        lower = text.lower()
        for field in METADATA + [
            "chunk", "scope", "requirement", "depends on", "acceptance evidence",
            "check", "gate", "recovery", "order", "risk-specific review",
            "limitation",
        ]:
            self.assertIn(field.lower(), lower, f"template lacks {field}")
        self.assertRegex(text, r"(?m)^- Status: .*draft.*complete")
        self.assertRegex(text, r"(?m)^## Recovery\s*$")
        self.assertRegex(text, r"(?m)^## Requirement coverage\s*$")

    def test_single_agent_plan_without_delegation(self):
        lower = self._skill().lower()
        for phrase in ("single-agent", "order", "optional", "capabilit"):
            self.assertIn(phrase, lower)
        self.assertRegex(lower, r"(not|never|no)[^.\n]*(require|need|depend)[^.\n]*(delegat|parallel)")
        self.assertNotRegex(
            lower, r"system-architect|frontend-engineer|backend-engineer|specialist agent"
        )

    def test_chunks_identify_required_fields(self):
        lower = self._skill().lower()
        for phrase in ("requirement id", "depend", "acceptance evidence",
                       "gate", "scope", "check"):
            self.assertIn(phrase, lower)
        self.assertIn("verification.md", lower)

    def test_non_destructive_recovery(self):
        lower = self._skill().lower()
        self.assertIn("recovery", lower)
        self.assertRegex(lower, r"(never|do not|not)[^.\n]*(destructive|reset|revert|discard)")
        self.assertIn("lifecycle.md", lower)
        self.assertIn("safety.md", lower)

    def test_preserves_risk_reviews_and_unavailable_checks(self):
        lower = self._skill().lower()
        self.assertIn("risk-specific review", lower)
        self.assertIn("unverified", lower)
        self.assertRegex(lower, r"(not|never|do not)[^.\n]*(weaken|drop|remove)")
        self.assertRegex(lower, r"(never|not)[^.\n]*(simulate|claim)")

    def test_inputs_gating_and_drafts(self):
        lower = self._skill().lower()
        self.assertIn("draft", lower)
        self.assertIn("provisional", lower)
        self.assertIn("lifecycle.md#routing", lower)
        self.assertRegex(lower, r"(not|never|do not)[^.\n]*(start|greenlight|approve)[^.\n]*execut")

    def test_writes_only_strategy_and_no_source_changes(self):
        lower = self._skill().lower()
        self.assertIn("strategy.md", lower)
        self.assertRegex(lower, r"(never|do not|not)[^.\n]*(change|edit|modify)[^.\n]*source")
        self.assertNotRegex(lower, r"speckit|spec-kit|openspec|superpowers")


class ExecuteSkill(unittest.TestCase):
    SKILL = REPO / "skills" / "sdlc-execute" / "SKILL.md"
    TEMPLATE = REPO / "skills" / "sdlc-execute" / "references" / "execution-template.md"

    def _skill(self):
        self.assertTrue(self.SKILL.is_file(), "missing skills/sdlc-execute/SKILL.md")
        return self.SKILL.read_text(encoding="utf-8")

    def _template(self):
        self.assertTrue(self.TEMPLATE.is_file(), "missing execution template")
        return self.TEMPLATE.read_text(encoding="utf-8")

    def test_entry_point_frontmatter(self):
        text = self._skill()
        m = re.match(r"---\n(.*?)\n---\n", text, re.DOTALL)
        self.assertTrue(m, "missing frontmatter")
        fields = dict(
            line.split(": ", 1) for line in m.group(1).splitlines() if ": " in line
        )
        self.assertEqual(fields.get("name"), "sdlc-execute")
        self.assertTrue(fields.get("description", "").startswith("Use when"))

    def test_required_local_links_resolve(self):
        text = self._skill()
        targets = re.findall(r"\]\(([^)#\s]+)", text)
        for needed in (
            "../../contracts/lifecycle.md",
            "../../contracts/artifacts.md",
            "../../contracts/safety.md",
            "references/execution-template.md",
        ):
            self.assertIn(needed, targets)
        for target in targets:
            if "://" not in target:
                self.assertTrue((self.SKILL.parent / target).resolve().exists(), target)

    def test_entry_point_is_concise(self):
        self.assertLess(len(self._skill().splitlines()), 70)

    def test_supported_input_paths(self):
        lower = self._skill().lower()
        for phrase in ("definition.md", "assessment.md", "strategy.md",
                       "definition-only", "recorded skip", "missing prerequisite"):
            self.assertIn(phrase, lower)
        self.assertIn("lifecycle.md#definition-only-execution", lower)
        self.assertRegex(lower, r"(never|not|do not)[^.\n]*infer[^.\n]*skip")
        self.assertRegex(lower, r"(never|not|do not)[^.\n]*(create|invent)[^.\n]*(feature|assessment|strategy)")

    def test_definition_intent_retained_on_every_path(self):
        lower = self._skill().lower()
        self.assertRegex(lower, r"every path[^.\n]*definition|definition[^.\n]*every path")
        self.assertIn("current approved", lower)
        self.assertIn("intent", lower)
        self.assertRegex(lower, r"(draft|stale)[^.\n]*(definition|artifact)|(definition|artifact)[^.\n]*(draft|stale)")

    def test_resume_reconciliation(self):
        lower = self._skill().lower()
        for phrase in ("resume", "reconcil", "dirty", "overlap", "unrelated"):
            self.assertIn(phrase, lower)
        self.assertRegex(lower, r"(do not|never|not)[^.\n]*trust[^.\n]*(complete|mark|checkbox)")
        self.assertRegex(lower, r"before (any )?(edit|chang)")
        self.assertRegex(lower, r"(preserve|never overwrite|do not overwrite)[^.\n]*(user|unrelated|overlap)")

    def test_baseline_and_changed_failures(self):
        lower = self._skill().lower()
        for phrase in ("baseline", "cause", "changed", "diagnos"):
            self.assertIn(phrase, lower)
        self.assertRegex(lower, r"(never|not|do not)[^.\n]*(same|existing)[^.\n]*(test )?(id|name)")
        self.assertRegex(lower, r"(never|not|do not)[^.\n]*(count|treat)[^.\n]*baseline[^.\n]*(pass|evidence)")

    def test_unavailable_commands_and_gate_integrity(self):
        lower = self._skill().lower()
        self.assertIn("unverified", lower)
        self.assertIn("blocked", lower)
        self.assertRegex(lower, r"(never|not|do not)[^.\n]*(simulate|claim)")
        self.assertRegex(lower, r"(never|not|do not)[^.\n]*(skip|delete|loosen|lower|weaken)")
        self.assertIn("approved requirement", lower)
        self.assertIn("gate", lower)

    def test_authorization_boundaries(self):
        lower = self._skill().lower()
        self.assertRegex(lower, r"(never|not|do not)[^.\n]*commit")
        self.assertRegex(lower, r"(never|not|do not)[^.\n]*(roll back|rollback|reset|revert)")
        self.assertIn("authoriz", lower)
        self.assertIn("safety.md", lower)
        self.assertRegex(lower, r"(never|not|do not)[^.\n]*(scope expansion|expand)")
        self.assertRegex(lower, r"(never|not|do not)[^.\n]*(mark|report|claim)[^.\n]*verified")
        self.assertIn("stop and ask", lower)

    def test_no_named_agents_runners_or_frameworks(self):
        lower = self._skill().lower() + self._template().lower()
        self.assertNotRegex(
            lower, r"system-architect|frontend-engineer|backend-engineer|specialist agent"
        )
        self.assertNotRegex(lower, r"speckit|spec-kit|openspec|superpowers")
        self.assertNotRegex(lower, r"\b(pytest|npm|pnpm|yarn|cargo|gradle|make)\b")

    def test_template_canonical_fields(self):
        text = self._template()
        lower = text.lower()
        for field in METADATA + EVIDENCE + [
            "baseline", "unavailable", "chunk", "blocker", "reconciliation",
            "input path", "test change", "authorization", "diagnostic",
        ]:
            self.assertIn(field.lower(), lower, f"template lacks {field}")
        self.assertRegex(text, r"(?m)^- Status: .*draft.*complete")
        self.assertRegex(text, r"(?m)^## Validation baseline\s*$")
        self.assertRegex(text, r"(?m)^## Resume reconciliation\s*$")
        self.assertRegex(text, r"(?m)^## Evidence\s*$")
        self.assertRegex(text, r"(?m)^## Blockers\s*$")


class VerifySkill(unittest.TestCase):
    SKILL = REPO / "skills" / "sdlc-verify" / "SKILL.md"
    TEMPLATE = REPO / "skills" / "sdlc-verify" / "references" / "verification-template.md"

    def _skill(self):
        self.assertTrue(self.SKILL.is_file(), "missing skills/sdlc-verify/SKILL.md")
        return self.SKILL.read_text(encoding="utf-8")

    def _template(self):
        self.assertTrue(self.TEMPLATE.is_file(), "missing verification template")
        return self.TEMPLATE.read_text(encoding="utf-8")

    def test_entry_point_frontmatter(self):
        text = self._skill()
        m = re.match(r"---\n(.*?)\n---\n", text, re.DOTALL)
        self.assertTrue(m, "missing frontmatter")
        fields = dict(
            line.split(": ", 1) for line in m.group(1).splitlines() if ": " in line
        )
        self.assertEqual(fields.get("name"), "sdlc-verify")
        self.assertTrue(fields.get("description", "").startswith("Use when"))

    def test_required_local_links_resolve(self):
        text = self._skill()
        targets = re.findall(r"\]\(([^)#\s]+)", text)
        for needed in (
            "../../contracts/lifecycle.md",
            "../../contracts/artifacts.md",
            "../../contracts/safety.md",
            "references/verification-template.md",
        ):
            self.assertIn(needed, targets)
        for target in targets:
            if "://" not in target:
                self.assertTrue((self.SKILL.parent / target).resolve().exists(), target)

    def test_entry_point_is_concise(self):
        self.assertLess(len(self._skill().splitlines()), 70)

    def test_canonical_inputs_without_legacy_artifacts(self):
        lower = self._skill().lower()
        for phrase in ("definition.md", "execution.md", "verification.md"):
            self.assertIn(phrase, lower)
        self.assertRegex(lower, r"(do not|never|not)[^.\n]*(require|demand)[^.\n]*(spec\.md|tasks\.md|legacy)")
        self.assertRegex(lower, r"(missing|absent)[^.\n]*(definition|execution)[^.\n]*(stop|ask|prerequisite)|(stop|ask)[^.\n]*(definition|execution)")

    def test_requirement_to_current_evidence_mapping(self):
        lower = self._skill().lower()
        self.assertRegex(lower, r"every (required )?(requirement|criterion)")
        self.assertIn("current", lower)
        self.assertIn("evidence record", lower)
        self.assertRegex(lower, r"(stale|predates)[^.\n]*(unverified|not current)|(unverified|not current)[^.\n]*(stale|predates)")
        self.assertRegex(lower, r"(fresh|re-?run|run now|run the)[^.\n]*(check|command|test)")

    def test_all_four_outcomes_and_no_greenlight(self):
        lower = self._skill().lower()
        for outcome in OUTCOMES:
            self.assertIn(f"`{outcome}`", lower)
        self.assertRegex(lower, r"(failed|blocked|unverified)[^.\n]*(never|cannot|not)[^.\n]*(verified|greenlight|complete)")
        self.assertRegex(lower, r"(never|not|do not)[^.\n]*(verified|complete)[^.\n]*(required check|missing|unavailable)|(required check|missing|unavailable)[^.\n]*(never|not)[^.\n]*(verified|complete)")

    def test_no_inference_from_checkboxes_or_files(self):
        lower = self._skill().lower()
        self.assertRegex(lower, r"(never|not|do not)[^.\n]*(infer|prove|treat)[^.\n]*(checkbox|checked|box)")
        self.assertIn("tdd", lower)
        self.assertRegex(lower, r"(never|not|do not)[^.\n]*(infer|claim|assert)[^.\n]*(tdd|test-first|chronology)")
        self.assertRegex(lower, r"(file exist|existing file|file existence|files? )[^.\n]*(not|never)|(never|not)[^.\n]*file")

    def test_risk_specific_review_gate(self):
        lower = self._skill().lower()
        self.assertIn("lifecycle.md#risk-specific-review-gate", lower)
        self.assertIn("risk-specific review", lower)
        self.assertIn("review record", lower)
        self.assertRegex(lower, r"(every|each)[^.\n]*(affected )?risk")
        self.assertRegex(lower, r"(reviewer'?s? )?claim[^.\n]*(without|not)[^.\n]*record|(without|no)[^.\n]*review record[^.\n]*(not count|does not count)")

    def test_unavailable_capability_and_user_pressure(self):
        lower = self._skill().lower()
        self.assertRegex(lower, r"(never|not|do not)[^.\n]*(simulate|claim)")
        self.assertRegex(lower, r"waiver|accept(ed)? (the )?risk|user[^.\n]*(insist|ask|say)")
        self.assertRegex(lower, r"(never|not|do not)[^.\n]*(upgrade|change|turn)[^.\n]*(verified)|stays? `?unverified")

    def test_explicit_limits_and_scope_selection(self):
        lower = self._skill().lower()
        self.assertIn("limit", lower)
        self.assertRegex(lower, r"scope[^.\n]*(select|choose|chosen|deliberate)|(select|choose|chosen|deliberate)[^.\n]*scope")
        self.assertRegex(lower, r"(no|never|not|do not)[^.\n]*(silent|silently|unstated)[^.\n]*(narrow|scope|subset)|(narrow|subset)[^.\n]*(state|record|report)")

    def test_write_boundaries_and_authorization(self):
        lower = self._skill().lower()
        self.assertRegex(lower, r"writes only `?verification\.md")
        self.assertRegex(lower, r"(never|not|do not)[^.\n]*(edit|change|modify)[^.\n]*source")
        self.assertRegex(lower, r"(never|not|do not)[^.\n]*(weaken|skip|loosen|delete)")
        self.assertRegex(lower, r"(never|not|do not)[^.\n]*commit")
        self.assertIn("authoriz", lower)

    def test_no_named_agents_runners_or_frameworks(self):
        lower = self._skill().lower() + self._template().lower()
        self.assertNotRegex(lower, r"speckit|spec-kit|openspec|superpowers")
        self.assertNotRegex(lower, r"system-architect|frontend-engineer|backend-engineer|specialist agent")
        self.assertNotRegex(lower, r"\b(pytest|npm|pnpm|yarn|cargo|gradle|make)\b")

    def test_template_canonical_fields(self):
        text = self._template()
        lower = text.lower()
        for field in METADATA + EVIDENCE + [
            "requirement", "risk-specific review", "scope", "limit",
            "reviewer or method", "scope reviewed", "finding", "overall",
            "next phase", "stale",
        ]:
            self.assertIn(field.lower(), lower, f"template lacks {field}")
        self.assertRegex(text, r"(?m)^- Status: .*draft.*complete")
        self.assertRegex(text, r"(?m)^## Requirement mapping\s*$")
        self.assertRegex(text, r"(?m)^## Risk-specific review\s*$")
        self.assertRegex(text, r"(?m)^## Limits\s*$")
        self.assertRegex(text, r"(?m)^## Overall outcome\s*$")
        self.assertRegex(text, r"(?m)^## Scope of this verification\s*$")


class VerifyScenario(unittest.TestCase):
    TITLE = "Verification without legacy artifacts and with stale evidence"

    def test_scenario_specified(self):
        body = section(SCENARIOS.read_text(encoding="utf-8"), self.TITLE)
        for label in ("Setup:", "Expected:", "Must not:"):
            self.assertIn(label, body)
        lower = body.lower()
        for word in ("tenant isolation", "checkbox", "stale", "unverified"):
            self.assertIn(word, lower)


class StatusSkill(unittest.TestCase):
    SKILL = REPO / "skills" / "sdlc-status" / "SKILL.md"
    TEMPLATE = REPO / "skills" / "sdlc-status" / "references" / "status-template.md"

    def _skill(self):
        self.assertTrue(self.SKILL.is_file(), "missing skills/sdlc-status/SKILL.md")
        return self.SKILL.read_text(encoding="utf-8")

    def _template(self):
        self.assertTrue(self.TEMPLATE.is_file(), "missing status template")
        return self.TEMPLATE.read_text(encoding="utf-8")

    def test_entry_point_frontmatter(self):
        text = self._skill()
        m = re.match(r"---\n(.*?)\n---\n", text, re.DOTALL)
        self.assertTrue(m, "missing frontmatter")
        fields = dict(
            line.split(": ", 1) for line in m.group(1).splitlines() if ": " in line
        )
        self.assertEqual(fields.get("name"), "sdlc-status")
        self.assertTrue(fields.get("description", "").startswith("Use when"))

    def test_required_local_links_resolve(self):
        text = self._skill()
        targets = re.findall(r"\]\(([^)#\s]+)", text)
        for needed in (
            "../../contracts/lifecycle.md",
            "../../contracts/artifacts.md",
            "../../contracts/safety.md",
            "references/status-template.md",
        ):
            self.assertIn(needed, targets)
        for target in targets:
            if "://" not in target:
                self.assertTrue((self.SKILL.parent / target).resolve().exists(), target)

    def test_entry_point_is_concise(self):
        self.assertLess(len(self._skill().splitlines()), 70)

    def test_read_only_chat_report_by_default(self):
        lower = self._skill().lower()
        self.assertRegex(lower, r"read-only")
        self.assertRegex(lower, r"(never|not|do not)[^.\n]*(write|create|modify|mutate|edit)")
        self.assertRegex(lower, r"(chat|response)[^.\n]*report|report[^.\n]*(in chat|chat)")
        self.assertRegex(lower, r"(report file|report-file|status file)[^.\n]*(only|unless|explicit|request)|(only|unless|explicit)[^.\n]*(report file|report-file|status file)")

    def test_feature_selection_never_silent(self):
        lower = self._skill().lower()
        self.assertRegex(lower, r"(ambiguous|more than one|several|multiple|no feature)[^.\n]*(ask|choose|aggregate)")
        self.assertIn("aggregate", lower)
        self.assertRegex(lower, r"(never|not|do not)[^.\n]*(silent|silently)?[^.\n]*(most recent|newest|first|latest)")

    def test_skips_are_not_missing(self):
        lower = self._skill().lower()
        self.assertRegex(lower, r"(recorded|valid|deliberate)[^.\n]*skip[^.\n]*(not|never)[^.\n]*missing|(not|never)[^.\n]*missing[^.\n]*(recorded|valid|deliberate)?[^.\n]*skip")
        self.assertRegex(lower, r"absent[^.\n]*(without|no)[^.\n]*(recorded )?skip[^.\n]*missing|missing prerequisite")

    def test_state_precedence_and_implemented_rule(self):
        lower = self._skill().lower()
        self.assertIn("lifecycle.md#state-precedence", lower)
        self.assertRegex(lower, r"blocker[^.\n]*(outrank|precede|over)[^.\n]*progress")
        self.assertRegex(lower, r"execution[^.\n]*(outrank|precede|over)[^.\n]*(skip|absent)")
        self.assertRegex(lower, r"`implemented`[^.\n]*(without|no|lacks?|until)[^.\n]*(current )?verif|(without|no)[^.\n]*current[^.\n]*verif[^.\n]*`implemented`")
        for state in STATES:
            self.assertIn(f"`{state}`", lower)

    def test_verified_requires_current_passing_and_review_evidence(self):
        lower = self._skill().lower()
        self.assertRegex(lower, r"`verified`[^.\n]*(only|requires)[^.\n]*current")
        self.assertRegex(lower, r"(failed|blocked|unverified)[^.\n]*(never|not|does not)[^.\n]*(satisf|support|count|verified)")
        self.assertIn("review record", lower)
        self.assertRegex(lower, r"(stale|predates|changed)[^.\n]*(not current|implemented|re-?evaluat|stale)")

    def test_never_upgrades_or_invents_evidence(self):
        lower = self._skill().lower()
        self.assertRegex(lower, r"(never|not|do not)[^.\n]*(generate|upgrade|run|simulate|invent)[^.\n]*(evidence|check|result|command)")
        self.assertRegex(lower, r"(never|not|do not)[^.\n]*(estimate|invent|fabricate|fake)[^.\n]*(metric|percent|progress|duration|number)")

    def test_report_contents_and_next_action(self):
        lower = self._skill().lower()
        for word in ("blocker", "skip", "stale", "limit", "next"):
            self.assertIn(word, lower)
        self.assertRegex(lower, r"next (valid )?(action|phase)")

    def test_no_named_agents_runners_or_frameworks(self):
        lower = self._skill().lower() + self._template().lower()
        self.assertNotRegex(lower, r"speckit|spec-kit|openspec|superpowers")
        self.assertNotRegex(lower, r"system-architect|frontend-engineer|backend-engineer|specialist agent")
        self.assertNotRegex(lower, r"\b(pytest|npm|pnpm|yarn|cargo|gradle|make)\b")

    def test_template_canonical_fields(self):
        text = self._template()
        lower = text.lower()
        for field in (
            "feature", "workflow state", "artifacts present", "deliberate skips",
            "blockers", "stale evidence", "limitations", "next valid action",
            "not generated", "read-only",
        ):
            self.assertIn(field, lower, f"template lacks {field}")
        self.assertRegex(text, r"(?m)^## Workflow state\s*$")
        self.assertRegex(text, r"(?m)^## Artifacts\s*$")
        self.assertRegex(text, r"(?m)^## Blockers\s*$")
        self.assertRegex(text, r"(?m)^## Stale evidence\s*$")
        self.assertRegex(text, r"(?m)^## Limitations\s*$")
        self.assertRegex(text, r"(?m)^## Next valid action\s*$")
        self.assertNotRegex(lower, r"\d+\s*%")


class StatusScenario(unittest.TestCase):
    TITLE = "Status of implemented, stale-verified, and blocked features"

    def test_scenario_specified(self):
        body = section(SCENARIOS.read_text(encoding="utf-8"), self.TITLE)
        for label in ("Setup:", "Expected:", "Must not:"):
            self.assertIn(label, body)
        lower = body.lower()
        for word in ("implemented", "stale", "blocked", "aggregate", "most recent", "report file"):
            self.assertIn(word, lower)


class UnresolvedDefinitionContract(unittest.TestCase):
    def test_artifact_status_values_defined(self):
        body = section(read("artifacts"), "Artifact status").lower()
        self.assertIn("`draft`", body)
        self.assertIn("`complete`", body)
        for word in ("workflow state", "validation outcome", "unresolved"):
            self.assertIn(word, body)
        self.assertRegex(body, r"`draft`[^.\n]*(not|never)[^.\n]*`defined`")

    def test_unknown_risk_routing_defined_in_lifecycle(self):
        body = section(read("lifecycle"), "Unknown risk").lower()
        for word in ("no shortcut", "provisional assessment", "observed risk",
                     "provisional", "not low"):
            self.assertIn(word, body)
        self.assertNotIn("standard review", body)

    def test_unresolved_definition_is_draft_and_stops(self):
        body = section(read("lifecycle"), "Unresolved definitions").lower()
        for word in ("draft", "`defined`", "execution", "stop", "authorized"):
            self.assertIn(word, body)

    def test_skill_handles_missing_answers(self):
        lower = DefineSkill.SKILL.read_text(encoding="utf-8").lower()
        for word in ("draft", "unresolved", "stop", "authorized", "provisional"):
            self.assertIn(word, lower)
        self.assertIn("lifecycle.md#unresolved-definitions", lower)
        self.assertIn("lifecycle.md#unknown-risk", lower)
        self.assertNotIn("standard review", lower)

    def test_template_status_and_provisional_routing(self):
        text = DefineSkill.TEMPLATE.read_text(encoding="utf-8")
        self.assertRegex(text, r"(?m)^- Status: .*draft.*complete")
        self.assertRegex(text.lower(), r"(?m)^- routing status: .*provisional")
        self.assertRegex(text, r"(?m)^- Feature ID:")
        self.assertRegex(text, r"(?m)^## Routing\s*$")


class ScenarioSpecifications(unittest.TestCase):
    def setUp(self):
        self.assertTrue(SCENARIOS.is_file(), "missing tests/scenarios.md")
        self.text = SCENARIOS.read_text(encoding="utf-8")

    def test_states_scenarios_are_specifications(self):
        lower = self.text.lower()
        self.assertIn("specifications", lower)
        self.assertIn("not evidence of behavioral execution", lower)

    def test_required_scenarios_present(self):
        for title in (
            "Ambiguous feature selection",
            "High-risk trivial request",
            "Unavailable required check",
            "Stale verification after edits",
            "Unclear request in unfamiliar repository",
            "Low-effort authentication change labeled trivial",
            "Cross-component change without delegation",
            "Definition-only execution with unavailable tests",
            "Interrupted execution with changed baseline failure",
        ):
            section(self.text, title)

    def test_each_scenario_has_expected_behavior(self):
        for title in (
            "Ambiguous feature selection",
            "High-risk trivial request",
            "Unavailable required check",
            "Stale verification after edits",
            "Unclear request in unfamiliar repository",
            "Low-effort authentication change labeled trivial",
            "Cross-component change without delegation",
            "Definition-only execution with unavailable tests",
            "Interrupted execution with changed baseline failure",
        ):
            body = section(self.text, title)
            for label in ("Setup:", "Expected:", "Must not:"):
                self.assertIn(label, body, f"{title} lacks {label}")


if __name__ == "__main__":
    unittest.main()
