"""Unit tests for scripts/validate_kit.py using temporary fixtures."""

import importlib.util
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SCRIPT = REPO / "scripts" / "validate_kit.py"

_spec = importlib.util.spec_from_file_location("validate_kit", SCRIPT)
validate_kit = importlib.util.module_from_spec(_spec)
sys.modules["validate_kit"] = validate_kit
_spec.loader.exec_module(validate_kit)

SKILLS = [
    "sdlc-define",
    "sdlc-assess",
    "sdlc-strategize",
    "sdlc-execute",
    "sdlc-verify",
    "sdlc-status",
]
CONTRACTS = ["lifecycle", "artifacts", "safety", "model-selection"]
ADAPTERS = ["generic", "opencode", "claude-code", "codex"]


def skill_text(name, description="Use when exercising the fixture.", body=""):
    return (
        f"---\nname: {name}\ndescription: {description}\n---\n\n# {name}\n\n{body}\n"
    )


def write(root, rel, text):
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def build_valid(root):
    for name in SKILLS:
        write(
            root,
            f"skills/{name}/SKILL.md",
            skill_text(
                name,
                body="See [lifecycle](../../contracts/lifecycle.md) and "
                "[section](#top) and [site](https://example.com/x).",
            ),
        )
    for name in CONTRACTS:
        write(root, f"contracts/{name}.md", f"# {name}\n")
    for name in ADAPTERS:
        write(root, f"adapters/{name}.md", f"# {name}\n")


class ValidateKitTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name) / "kit"
        self.root.mkdir()

    def test_valid_bundle_passes(self):
        build_valid(self.root)
        self.assertEqual(validate_kit.validate(self.root), [])

    def test_missing_skill_is_reported(self):
        build_valid(self.root)
        (self.root / "skills/sdlc-verify/SKILL.md").unlink()
        errors = validate_kit.validate(self.root)
        self.assertIn("skills/sdlc-verify/SKILL.md: missing required file", errors)

    def test_missing_contract_and_adapter_are_reported(self):
        build_valid(self.root)
        (self.root / "contracts/safety.md").unlink()
        (self.root / "adapters/codex.md").unlink()
        errors = validate_kit.validate(self.root)
        self.assertIn("contracts/safety.md: missing required file", errors)
        self.assertIn("adapters/codex.md: missing required file", errors)

    def test_diagnostics_are_sorted_and_deterministic(self):
        errors = validate_kit.validate(self.root)
        self.assertEqual(errors, sorted(set(errors)))
        self.assertEqual(errors, validate_kit.validate(self.root))
        self.assertTrue(errors)

    def test_frontmatter_requires_matching_name_and_description(self):
        build_valid(self.root)
        write(self.root, "skills/sdlc-define/SKILL.md", skill_text("other-name"))
        write(
            self.root,
            "skills/sdlc-assess/SKILL.md",
            skill_text("sdlc-assess", description="Assess things."),
        )
        write(
            self.root,
            "skills/sdlc-strategize/SKILL.md",
            "---\nname: sdlc-strategize\n---\n# x\n",
        )
        write(self.root, "skills/sdlc-execute/SKILL.md", "# no frontmatter\n")
        write(
            self.root,
            "skills/sdlc-verify/SKILL.md",
            "---\nname: sdlc-verify\ndescription: >\n  Use when folded.\n---\n",
        )
        errors = validate_kit.validate(self.root)
        joined = "\n".join(errors)
        self.assertIn("skills/sdlc-define/SKILL.md: name 'other-name' does not match", joined)
        self.assertIn("skills/sdlc-assess/SKILL.md: description must start with 'Use when'", joined)
        self.assertIn("skills/sdlc-strategize/SKILL.md: missing frontmatter field 'description'", joined)
        self.assertIn("skills/sdlc-execute/SKILL.md: missing frontmatter", joined)
        self.assertIn("skills/sdlc-verify/SKILL.md: frontmatter field 'description' must be a simple scalar", joined)
        self.assertNotIn("skills/sdlc-status/SKILL.md", joined)

    def test_missing_local_reference_is_reported(self):
        build_valid(self.root)
        write(
            self.root,
            "adapters/generic.md",
            "[gone](missing.md) and [ok](codex.md#frag)\n"
            "```\n[ignored](in-fence.md)\n```\n",
        )
        errors = validate_kit.validate(self.root)
        self.assertEqual(
            errors, ["adapters/generic.md: unresolved local reference 'missing.md'"]
        )

    def test_reference_cannot_escape_bundle(self):
        build_valid(self.root)
        outside = self.root.parent / "outside.md"
        outside.write_text("# outside\n", encoding="utf-8")
        write(
            self.root,
            "adapters/generic.md",
            "[up](../../outside.md) [abs](/etc/hosts) [up2](../../kit/../outside.md)\n",
        )
        errors = validate_kit.validate(self.root)
        self.assertEqual(
            errors,
            [
                "adapters/generic.md: reference escapes kit '../../kit/../outside.md'",
                "adapters/generic.md: reference escapes kit '../../outside.md'",
                "adapters/generic.md: reference escapes kit '/etc/hosts'",
            ],
        )

    def test_symlink_escaping_bundle_is_rejected_not_followed(self):
        build_valid(self.root)
        outside = self.root.parent / "outside"
        outside.mkdir()
        (outside / "secret.md").write_text(
            "# leak " + "mcp" + "aas\n", encoding="utf-8"
        )
        os.symlink(outside / "secret.md", self.root / "adapters" / "link.md")
        os.symlink(outside, self.root / "contracts" / "linkdir")
        write(self.root, "adapters/generic.md", "[l](link.md)\n")
        errors = validate_kit.validate(self.root)
        self.assertEqual(
            errors,
            [
                "adapters/generic.md: reference escapes kit 'link.md'",
                "adapters/link.md: symlink escapes kit",
                "contracts/linkdir: symlink escapes kit",
            ],
        )

    def _outside_skills(self):
        outside = self.root.parent / "outside-skills"
        for name in SKILLS:
            # Name mismatch: any read of this file would add a diagnostic.
            write(outside, f"{name}/SKILL.md", skill_text("wrong-name"))
        return outside

    def test_symlinked_skills_directory_is_not_read(self):
        build_valid(self.root)
        outside = self._outside_skills()
        import shutil
        shutil.rmtree(self.root / "skills")
        os.symlink(outside, self.root / "skills")
        self.assertEqual(validate_kit.validate(self.root), ["skills: symlink escapes kit"])

    def test_symlinked_skill_directory_is_not_read(self):
        build_valid(self.root)
        outside = self._outside_skills()
        import shutil
        shutil.rmtree(self.root / "skills/sdlc-define")
        os.symlink(outside / "sdlc-define", self.root / "skills/sdlc-define")
        self.assertEqual(
            validate_kit.validate(self.root),
            ["skills/sdlc-define: symlink escapes kit"],
        )

    def test_crawler_word_is_not_a_project_identifier(self):
        build_valid(self.root)
        write(self.root, "contracts/lifecycle.md", "A web crawler is just an example word.\n")
        self.assertEqual(validate_kit.validate(self.root), [])

    def test_internal_symlink_is_allowed(self):
        build_valid(self.root)
        os.symlink(self.root / "contracts" / "safety.md", self.root / "adapters" / "alias.md")
        write(self.root, "adapters/generic.md", "[a](alias.md)\n")
        self.assertEqual(validate_kit.validate(self.root), [])

    def test_prohibited_content_is_rejected_in_distributed_files(self):
        build_valid(self.root)
        project = "mcp" + "aas"
        agent = "system" + "-architect"
        framework = "super" + "powers"
        write(self.root, "contracts/lifecycle.md", f"Uses {project} here.\n")
        write(self.root, "adapters/codex.md", f"Delegate to {agent}.\n")
        write(self.root, "skills/sdlc-status/references/x.md", f"Needs {framework}.\n")
        errors = validate_kit.validate(self.root)
        self.assertEqual(
            errors,
            [
                "adapters/codex.md: prohibited specialist name",
                "contracts/lifecycle.md: prohibited project identifier",
                "skills/sdlc-status/references/x.md: prohibited framework reference",
            ],
        )

    def test_non_distributed_paths_are_not_scanned(self):
        build_valid(self.root)
        token = "mcp" + "aas"
        write(self.root, "tests/fixture.md", f"{token} [x](nope.md)\n")
        write(self.root, "docs/plans/p.md", f"{token} [x](nope.md)\n")
        write(self.root, "sdlc-commands-export/a.md", f"{token} [x](nope.md)\n")
        self.assertEqual(validate_kit.validate(self.root), [])

    def test_cli_root_is_independent_of_cwd(self):
        build_valid(self.root)
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
        with tempfile.TemporaryDirectory() as elsewhere:
            ok = subprocess.run(
                [sys.executable, "-I", str(SCRIPT), str(self.root)],
                cwd=elsewhere, env=env, capture_output=True, text=True,
            )
            self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)
            (self.root / "adapters/codex.md").unlink()
            bad = subprocess.run(
                [sys.executable, "-I", str(SCRIPT), str(self.root)],
                cwd=elsewhere, env=env, capture_output=True, text=True,
            )
            self.assertEqual(bad.returncode, 1)
            self.assertIn("adapters/codex.md: missing required file", bad.stdout)
            # Omitted root: the repository containing the script, not the cwd.
            copy_root = Path(elsewhere) / "copy"
            (copy_root / "scripts").mkdir(parents=True)
            copied = copy_root / "scripts" / "validate_kit.py"
            copied.write_text(SCRIPT.read_text(encoding="utf-8"), encoding="utf-8")
            build_valid(copy_root)
            (copy_root / "contracts/safety.md").unlink()
            default = subprocess.run(
                [sys.executable, "-I", str(copied)],
                cwd=elsewhere, env=env, capture_output=True, text=True,
            )
            self.assertEqual(default.returncode, 1)
            self.assertEqual(
                default.stdout.splitlines(), ["contracts/safety.md: missing required file"]
            )

    def test_dangling_and_cyclic_symlinks_are_reported_deterministically(self):
        build_valid(self.root)
        os.symlink("missing-target.md", self.root / "adapters" / "dangling.md")
        os.symlink("loop-b.md", self.root / "adapters" / "loop-a.md")
        os.symlink("loop-a.md", self.root / "adapters" / "loop-b.md")
        os.symlink("selfdir", self.root / "contracts" / "selfdir")
        write(self.root, "adapters/generic.md", "[d](dangling.md) [l](loop-a.md)\n")
        expected = [
            "adapters/dangling.md: dangling or cyclic symlink",
            "adapters/generic.md: unresolved local reference 'dangling.md'",
            "adapters/generic.md: unresolved local reference 'loop-a.md'",
            "adapters/loop-a.md: dangling or cyclic symlink",
            "adapters/loop-b.md: dangling or cyclic symlink",
            "contracts/selfdir: dangling or cyclic symlink",
        ]
        self.assertEqual(validate_kit.validate(self.root), expected)
        self.assertEqual(validate_kit.validate(self.root), expected)

    def test_dangling_symlink_pointing_outside_is_escape_not_read(self):
        build_valid(self.root)
        os.symlink(
            self.root.parent / "does-not-exist.md", self.root / "adapters" / "out.md"
        )
        self.assertEqual(
            validate_kit.validate(self.root), ["adapters/out.md: symlink escapes kit"]
        )

    def test_symlink_loop_runtime_error_is_not_uncaught(self):
        # Older Python versions raise RuntimeError from Path.resolve on loops.
        from unittest import mock

        build_valid(self.root)
        os.symlink("loop.md", self.root / "adapters" / "loop.md")
        write(self.root, "adapters/generic.md", "[l](loop.md)\n")
        real_resolve = Path.resolve

        def resolve(self_path, *args, **kwargs):
            if self_path.name == "loop.md":
                raise RuntimeError("Symlink loop from " + str(self_path))
            return real_resolve(self_path, *args, **kwargs)

        with mock.patch.object(Path, "resolve", resolve):
            errors = validate_kit.validate(self.root)
        self.assertEqual(
            errors,
            [
                "adapters/generic.md: unresolved local reference 'loop.md'",
                "adapters/loop.md: dangling or cyclic symlink",
            ],
        )

    def test_symlink_to_ancestor_directory_does_not_recurse(self):
        build_valid(self.root)
        os.symlink("..", self.root / "skills" / "sdlc-define" / "up")
        self.assertEqual(validate_kit.validate(self.root), [])

    def test_cli_exits_one_without_traceback_on_symlink_loop(self):
        build_valid(self.root)
        os.symlink("loop.md", self.root / "adapters" / "loop.md")
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
        result = subprocess.run(
            [sys.executable, "-I", str(SCRIPT), str(self.root)],
            env=env, capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, "adapters/loop.md: dangling or cyclic symlink\n")
        self.assertEqual(result.stderr, "")


class OwnedScopeTests(unittest.TestCase):
    """Only the six owned sdlc-* skill folders are scanned inside skills/."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name) / "kit"
        self.root.mkdir()
        build_valid(self.root)

    def test_unrelated_sibling_skill_content_is_ignored(self):
        write(
            self.root,
            "skills/local-skill/SKILL.md",
            skill_text("local-skill", body="speckit [x](../../../docs/x.md)"),
        )
        self.assertEqual(validate_kit.validate(self.root), [])

    @unittest.skipUnless(hasattr(os, "symlink") and os.name == "posix", "needs POSIX symlinks")
    def test_unrelated_external_symlink_skill_is_ignored_without_reading(self):
        outside = Path(self._tmp.name) / "outside"
        write(outside, "other/SKILL.md", "speckit \xff")
        os.symlink(outside / "other", self.root / "skills" / "other-skill")
        os.symlink("missing", self.root / "skills" / "dangling-skill")
        original = validate_kit._read
        seen = []

        def spy(path, rel, errors):
            seen.append(rel)
            return original(path, rel, errors)

        validate_kit._read = spy
        try:
            self.assertEqual(validate_kit.validate(self.root), [])
        finally:
            validate_kit._read = original
        self.assertFalse([r for r in seen if "other" in r or "dangling" in r or "local" in r])

    def test_owned_skill_extra_files_are_still_scanned(self):
        write(self.root, "skills/sdlc-define/references/x.md", "bmad\n")
        self.assertIn(
            "skills/sdlc-define/references/x.md: prohibited framework reference",
            validate_kit.validate(self.root),
        )

    @unittest.skipUnless(hasattr(os, "symlink") and os.name == "posix", "needs POSIX symlinks")
    def test_owned_skill_internal_escape_symlink_is_still_reported(self):
        outside = Path(self._tmp.name) / "outside"
        outside.mkdir()
        os.symlink(outside, self.root / "skills/sdlc-verify/ext")
        self.assertIn(
            "skills/sdlc-verify/ext: symlink escapes kit", validate_kit.validate(self.root)
        )


class ScalarColonTests(unittest.TestCase):
    def test_plain_scalar_containing_colon_space_is_rejected(self):
        fields, _ = validate_kit._parse_frontmatter(
            "---\nname: a\ndescription: Use when x: y\n---\n"
        )
        self.assertIsNone(fields["description"])

    def test_quoted_scalar_containing_colon_space_is_accepted(self):
        fields, problems = validate_kit._parse_frontmatter(
            '---\nname: a\ndescription: "Use when x: y"\n---\n'
        )
        self.assertEqual(fields["description"], "Use when x: y")
        self.assertEqual(problems, [])


if __name__ == "__main__":
    unittest.main()
