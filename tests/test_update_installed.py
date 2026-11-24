"""Behavioral tests for scripts/update_installed.py.

Each test runs the script against a temporary HOME, so no real harness
configuration is read or written.
"""

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SCRIPT = REPO / "scripts" / "update_installed.py"


class UpdateInstalled(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.home = Path(self._tmp.name)
        self.xdg = self.home / ".config"
        self.xdg.mkdir(parents=True)

    def run_script(self, *args, expect=0):
        env = dict(os.environ)
        env.update(
            HOME=str(self.home),
            XDG_CONFIG_HOME=str(self.xdg),
            XDG_STATE_HOME=str(self.home / ".local/state"),
        )
        proc = subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            capture_output=True, text=True, env=env,
        )
        self.assertEqual(
            proc.returncode, expect,
            f"exit {proc.returncode}\nstdout:\n{proc.stdout}\nstderr:\n{proc.stderr}",
        )
        return proc.stdout

    def install(self):
        out = self.run_script("opencode")
        root = self.xdg / "opencode" / "skills" / "sdlc-kit"
        self.assertTrue((root / "skills/sdlc-define/SKILL.md").is_file())
        self.assertTrue((root / "contracts/lifecycle.md").is_file())
        self.assertFalse((root / "contracts/model-selection.md").exists())
        self.assertTrue((root / "scripts/validate_kit.py").is_file())
        return root, out

    def test_fresh_install_writes_bundle_and_manifest(self):
        root, out = self.install()
        manifest = json.loads((root / "INSTALLATION.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["target"], "opencode")
        self.assertEqual(manifest["schema_version"], 2)
        self.assertIn("files_sha256", manifest)
        self.assertIn("installed", out)

    def test_second_run_is_up_to_date(self):
        self.install()
        out = self.run_script("opencode")
        self.assertIn("up-to-date", out)

    def test_changed_file_is_refused_without_force(self):
        root, _ = self.install()
        target = root / "skills/sdlc-define/SKILL.md"
        target.write_text("locally edited\n", encoding="utf-8")
        out = self.run_script("opencode", expect=1)
        self.assertIn("refused", out)
        self.assertIn("changed since the last update", out)
        self.assertEqual(target.read_text(encoding="utf-8"), "locally edited\n")
        out = self.run_script("opencode", "--force")
        self.assertIn("updated", out)
        self.assertNotEqual(target.read_text(encoding="utf-8"), "locally edited\n")

    def test_unmanaged_file_is_refused_without_force(self):
        root = self.xdg / "opencode" / "skills" / "sdlc-kit"
        target = root / "contracts" / "artifacts.md"
        target.parent.mkdir(parents=True)
        target.write_text("someone else's file\n", encoding="utf-8")
        out = self.run_script("opencode", expect=1)
        self.assertIn("not managed by this script", out)
        self.run_script("opencode", "--force")
        self.assertIn("## Canonical artifacts", target.read_text(encoding="utf-8"))

    def test_stale_managed_file_is_removed(self):
        root, _ = self.install()
        manifest_path = root / "INSTALLATION.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        stale = root / "contracts" / "removed.md"
        stale.write_text("old\n", encoding="utf-8")
        manifest["files_sha256"]["contracts/removed.md"] = __import__("hashlib").sha256(
            stale.read_bytes()
        ).hexdigest()
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
        out = self.run_script("opencode")
        self.assertIn("1 removed", out)
        self.assertFalse(stale.exists())

    def test_refresh_removes_legacy_model_contract_and_preserves_tracking(self):
        root, _ = self.install()
        helper = root / "skills/sdlc-status/references/status_tracking.py"
        original_helper = helper.read_bytes()
        legacy = root / "contracts/model-selection.md"
        legacy.write_text("# Historical model routing\n", encoding="utf-8")
        manifest_path = root / "INSTALLATION.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        manifest["files_sha256"]["contracts/model-selection.md"] = hashlib.sha256(
            legacy.read_bytes()).hexdigest()
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")

        out = self.run_script("opencode")

        self.assertIn("1 removed", out)
        self.assertFalse(legacy.exists())
        self.assertEqual(helper.read_bytes(), original_helper)
        procedure = root / "skills/sdlc-status/references/status-tracking.md"
        self.assertIn("## Recording the model", procedure.read_text(encoding="utf-8"))
        phase = root / "skills/sdlc-define/SKILL.md"
        self.assertIn("automatically record run start", phase.read_text(encoding="utf-8"))

    def test_existing_kit_without_manifest_is_adopted(self):
        root = self.home / ".claude"
        root.mkdir()
        for directory in ("skills", "contracts", "adapters"):
            shutil.copytree(REPO / directory, root / directory)
        out = self.run_script("claude-code")
        self.assertIn("adopted", out)
        self.assertTrue((root / ".sdlc-kit-install.json").is_file())
        self.assertFalse((root / "README.md").exists())

    def test_dry_run_writes_nothing(self):
        out = self.run_script("codex", "--dry-run")
        self.assertIn("installed", out)
        self.assertFalse((self.home / ".agents").exists())

    def test_unrequested_flags_are_rejected(self):
        for flag in ("--list", "--source", "--root", "--no-validate"):
            with self.subTest(flag=flag):
                proc = subprocess.run(
                    [sys.executable, str(SCRIPT), "opencode", flag],
                    capture_output=True, text=True,
                    env={
                        **os.environ,
                        "HOME": str(self.home),
                        "XDG_CONFIG_HOME": str(self.xdg),
                    },
                )
                self.assertEqual(proc.returncode, 2)

    def test_unknown_target_is_a_usage_error(self):
        proc = subprocess.run(
            [sys.executable, str(SCRIPT), "nope"],
            capture_output=True, text=True,
            env={**os.environ, "HOME": str(self.home), "XDG_CONFIG_HOME": str(self.xdg)},
        )
        self.assertEqual(proc.returncode, 2)


if __name__ == "__main__":
    unittest.main()
