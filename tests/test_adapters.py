"""Structural tests for adapters, README, and whole-bundle relocation.

These check that each adapter states its capability mapping, fallbacks,
official sources, and documentation-check date, and that the distributed
bundle validates when relocated as a whole. They are not proof that any
native runtime loads the kit: no harness was run.
"""

import importlib.util
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SCRIPT = REPO / "scripts" / "validate_kit.py"

_spec = importlib.util.spec_from_file_location("validate_kit_adapters", SCRIPT)
validate_kit = importlib.util.module_from_spec(_spec)
sys.modules["validate_kit_adapters"] = validate_kit
_spec.loader.exec_module(validate_kit)

ADAPTERS = ["generic", "opencode", "claude-code", "codex"]
NATIVE = ["opencode", "claude-code", "codex"]
CAPABILITIES = [
    "Discovery", "File reading", "File editing", "Search",
    "Command execution", "Questions", "Task tracking", "Delegation",
    "Evidence collection",
]
SOURCES = {
    "opencode": [
        "https://opencode.ai/v2/docs/skills",
        "https://opencode.ai/v2/docs/tools",
    ],
    "claude-code": [
        "https://code.claude.com/docs/en/skills.md",
        "https://code.claude.com/docs/en/tools-reference.md",
    ],
    "codex": ["https://developers.openai.com/codex/build-skills.md"],
}
CHECK_DATE = "2026-10-31"


def adapter_text(name):
    path = REPO / "adapters" / f"{name}.md"
    if not path.is_file():
        raise AssertionError(f"missing adapters/{name}.md")
    return path.read_text(encoding="utf-8")


def section(text, heading):
    match = re.search(rf"(?m)^## {re.escape(heading)}\s*$", text)
    if not match:
        raise AssertionError(f"missing section: {heading}")
    rest = text[match.end():]
    nxt = re.search(r"(?m)^## ", rest)
    return rest[: nxt.start()] if nxt else rest


def table_rows(body):
    rows = {}
    for line in body.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if line.strip().startswith("|") and len(cells) >= 3:
            rows[cells[0].strip("*` ")] = cells
    return rows


class AdapterStructure(unittest.TestCase):
    def test_capability_table_covers_all_capabilities(self):
        for name in ADAPTERS:
            rows = table_rows(section(adapter_text(name), "Capability mapping"))
            for cap in CAPABILITIES:
                self.assertIn(cap, rows, f"{name} lacks capability row {cap}")
                native, fallback = rows[cap][1], rows[cap][2]
                self.assertTrue(native, f"{name}/{cap} empty mapping")
                self.assertTrue(fallback, f"{name}/{cap} empty fallback")

    def test_fallback_rules_do_not_weaken_verification(self):
        for name in ADAPTERS:
            body = section(adapter_text(name), "Fallback rules").lower()
            for needle in ("chat", "checklist", "single-agent", "unverified",
                           "blocked"):
                self.assertIn(needle, body, f"{name} fallback lacks {needle}")
            self.assertRegex(body, r"never (?:simulate|fabricate|claim)",
                             f"{name} must forbid fabricated evidence")

    def test_command_execution_row_forbids_invented_pass(self):
        for name in ADAPTERS:
            rows = table_rows(section(adapter_text(name), "Capability mapping"))
            fb = rows["Command execution"][2].lower()
            self.assertIn("unverified", fb, name)

    def test_shared_contracts_stay_authoritative(self):
        for name in ADAPTERS:
            text = adapter_text(name)
            for target in ("lifecycle.md", "artifacts.md", "safety.md"):
                self.assertIn(f"../contracts/{target}", text, f"{name}: {target}")
            self.assertRegex(text.lower(), r"authoritative", name)
            self.assertRegex(text.lower(), r"permission", name)

    def test_native_adapters_cite_official_sources_and_date(self):
        for name in NATIVE:
            body = section(adapter_text(name), "Sources")
            for url in SOURCES[name]:
                self.assertIn(url, body, f"{name} lacks source {url}")
            self.assertIn(CHECK_DATE, body, f"{name} lacks check date")
        self.assertNotIn("opencode.ai/docs", "".join(
            adapter_text("opencode").split("opencode.ai/v2/docs")))

    def test_generic_adapter_declares_no_native_claims(self):
        text = adapter_text("generic").lower()
        self.assertIn("no native", text)
        self.assertIn("generic", text)

    def test_runtime_behavior_is_marked_untested(self):
        for name in NATIVE:
            body = section(adapter_text(name), "Untested").lower()
            self.assertIn("not tested", body, name)
            self.assertNotRegex(body, r"(?<!not )\bverified support\b", name)

    def test_native_adapters_have_manual_setup_with_safety_steps(self):
        for name in NATIVE:
            body = section(adapter_text(name), "Manual setup").lower()
            for needle in ("permission", "does not exist", "reload",
                           "absolute", "validate_kit.py", "no installer"):
                self.assertIn(needle, body, f"{name} setup lacks {needle}")
            self.assertRegex(body, r"symlink", name)
            self.assertRegex(body, r"manual.load|manual fallback", name)

    def test_codex_does_not_invent_fixed_tool_names(self):
        text = adapter_text("codex")
        self.assertRegex(section(text, "Capability mapping"),
                         r"(?i)capabilit(?:y|ies).{0,80}(?:at run ?time|dynamic|offered)")
        self.assertNotRegex(text, r"(?i)\b(?:apply_patch|shell_command|update_plan)\b")

    def test_native_paths_use_current_documented_locations(self):
        self.assertIn("v2", adapter_text("opencode"))
        self.assertIn(".opencode/skills", adapter_text("opencode"))
        self.assertIn(".claude/skills", adapter_text("claude-code"))
        self.assertIn(".agents/skills", adapter_text("codex"))

    def test_adapters_keep_distribution_constraints(self):
        for name in ADAPTERS:
            self.assertEqual(
                [e for e in validate_kit.validate(REPO) if e.startswith(f"adapters/{name}")],
                [],
            )


class ReadmeStructure(unittest.TestCase):
    def setUp(self):
        path = REPO / "README.md"
        self.assertTrue(path.is_file(), "missing README.md")
        self.text = path.read_text(encoding="utf-8")
        self.lower = self.text.lower()

    def test_links_every_adapter_and_contract(self):
        for name in ADAPTERS:
            self.assertIn(f"adapters/{name}.md", self.text)
        for name in ("lifecycle", "artifacts", "safety"):
            self.assertIn(f"contracts/{name}.md", self.text)

    def test_explains_complete_bundle_and_isolated_skill_unsupported(self):
        self.assertIn("complete bundle", self.lower)
        self.assertRegex(self.lower, r"isolated skill[^.]*unsupported")
        self.assertIn("../../contracts", self.text)

    def test_states_no_installer_and_untested_runtimes(self):
        self.assertIn("no installer", self.lower)
        self.assertRegex(self.lower, r"not tested|untested")
        self.assertIn("validate_kit.py", self.text)


class Relocation(unittest.TestCase):
    """Whole-bundle relocation: references outside skill folders must resolve."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.tmp = Path(self._tmp.name)

    def _copy_bundle(self, dest):
        dest.mkdir(parents=True)
        for d in ("skills", "contracts", "adapters"):
            shutil.copytree(REPO / d, dest / d, symlinks=True)
        shutil.copy2(REPO / "README.md", dest / "README.md")
        return dest

    def _cli(self, root):
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
        return subprocess.run(
            [sys.executable, "-I", str(SCRIPT), str(root)],
            cwd=self.tmp, env=env, capture_output=True, text=True,
        )

    def test_relocated_bundle_with_spaces_validates(self):
        root = self._copy_bundle(self.tmp / "dir with spaces" / "kit v1")
        self.assertEqual(validate_kit.validate(root), [])
        result = self._cli(root)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_symlinked_parent_path_validates(self):
        real = self._copy_bundle(self.tmp / "real" / "kit")
        os.symlink(self.tmp / "real", self.tmp / "alias")
        self.assertEqual(validate_kit.validate(self.tmp / "alias" / "kit"), [])
        self.assertTrue(real.is_dir())

    def test_colocated_layout_under_dot_directory_validates(self):
        for base in (".claude", ".opencode", ".agents"):
            root = self._copy_bundle(self.tmp / f"project-{base[1:]}" / base)
            self.assertEqual(validate_kit.validate(root), [], base)
            ref = (root / "skills/sdlc-define/SKILL.md").parent / "../../contracts/lifecycle.md"
            self.assertTrue(ref.resolve().is_file(), base)

    def test_isolated_skill_copy_is_unsupported_and_detected(self):
        for name in validate_kit.SKILLS:
            root = self.tmp / f"isolated-{name}"
            shutil.copytree(REPO / "skills" / name, root / "skills" / name)
            errors = validate_kit.validate(root)
            self.assertTrue(
                any("unresolved local reference '../../contracts/" in e
                    and e.startswith(f"skills/{name}/SKILL.md") for e in errors),
                f"{name}: {errors}",
            )

    def test_missing_shared_reference_in_relocated_bundle_is_detected(self):
        root = self._copy_bundle(self.tmp / "partial")
        (root / "contracts" / "safety.md").unlink()
        errors = validate_kit.validate(root)
        self.assertIn("contracts/safety.md: missing required file", errors)
        self.assertTrue(any("unresolved local reference" in e for e in errors))

    def test_skill_references_resolve_from_each_skill_folder(self):
        root = self._copy_bundle(self.tmp / "resolve" / "kit")
        for name in validate_kit.SKILLS:
            skill = root / "skills" / name / "SKILL.md"
            for target in re.findall(r"\]\((\.\./\.\./[^)#]+)", skill.read_text(encoding="utf-8")):
                self.assertTrue((skill.parent / target).resolve().is_file(), f"{name}: {target}")


class GenericFallbackScenario(unittest.TestCase):
    TITLE = "Generic harness with no optional capabilities"

    def test_scenario_specified(self):
        text = (REPO / "tests" / "scenarios.md").read_text(encoding="utf-8")
        body = section(text, self.TITLE)
        for label in ("Setup:", "Expected:", "Must not:"):
            self.assertIn(label, body)
        low = body.lower()
        for needle in ("chat", "checklist", "single-agent", "unverified"):
            self.assertIn(needle, low)


class PermissionBoundaries(unittest.TestCase):
    """A denied skill or capability must not be reached by another route."""

    def test_every_adapter_prohibits_evading_a_denial(self):
        for name in ADAPTERS:
            body = section(adapter_text(name), "Permission boundaries").lower()
            for needle in ("denied", "alternate", "delegat", "reading",
                           "authorized mechanism", "retry",
                           "chat consent"):
                self.assertIn(needle, body, f"{name} boundaries lack {needle}")
            self.assertRegex(body, r"chat consent[^.]*(?:not|never)[^.]*(?:enough|sufficient)", name)
            self.assertRegex(body, r"never[^.]*(?:load|read)[^.]*skill", name)

    def test_manual_load_is_never_a_workaround_for_denial(self):
        for name in ADAPTERS:
            text = adapter_text(name)
            self.assertNotRegex(text, r"(?i)manual load only with the user'?s consent", name)
            for m in re.finditer(r"(?i)manual.load", text):
                window = text[max(0, m.start() - 250): m.end() + 250].lower()
                if "## permission boundaries" in window:
                    continue
                self.assertTrue(
                    "not denied" in window or "denied" in window,
                    f"{name}: manual load without denial guard near: {window[:80]}")

    def test_opencode_discovery_locations_are_accurate(self):
        text = adapter_text("opencode")
        for loc in ("~/.config/opencode/skills", "~/.claude/skills",
                    "~/.agents/skills", ".opencode/skills", ".claude/skills",
                    ".agents/skills"):
            self.assertIn(loc, text)
        self.assertRegex(text.lower(), r"current directory up to the project root")

    def test_opencode_setup_preserves_existing_config(self):
        body = section(adapter_text("opencode"), "Manual setup").lower()
        for needle in ("append", "merge", "do not replace", "backup", "diff",
                       "unrelated", "permission"):
            self.assertIn(needle, body, f"opencode setup lacks {needle}")
        self.assertIn("https://opencode.ai/v2/docs/config",
                      section(adapter_text("opencode"), "Sources"))

    def test_collision_checks_cover_every_destination(self):
        for name, base in (("opencode", ".opencode"), ("claude-code", ".claude"),
                           ("codex", ".agents")):
            body = section(adapter_text(name), "Manual setup")
            for dest in ("contracts", "adapters"):
                self.assertIn(f"test ! -e {base}/{dest}", body, f"{name}: {dest}")
            self.assertIn(f"test ! -e {base}/skills/sdlc-define", body, name)

    def test_untested_sibling_directory_caveat_and_validator_cwd(self):
        for name in NATIVE:
            self.assertIn("sibling", section(adapter_text(name), "Untested").lower(), name)
            setup = section(adapter_text(name), "Manual setup").lower()
            self.assertIn("working directory", setup, name)
            self.assertIn("validate_kit.py", setup, name)
            self.assertRegex(setup, r"copied|from the source", name)

    def test_generic_scenario_links_recorded_simulation(self):
        text = (REPO / "tests" / "scenarios.md").read_text(encoding="utf-8")
        body = section(text, GenericFallbackScenario.TITLE)
        self.assertIn("tests/results/adapters.md", body)
        self.assertTrue((REPO / "tests" / "results" / "adapters.md").is_file())


if __name__ == "__main__":
    unittest.main()
