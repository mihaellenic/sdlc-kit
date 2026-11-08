"""Distribution and documentation tests for the status tracking helper.

Complete relocated bundle fixtures are built in temporary directories from the
real ``bundle_files`` mapping and each Target layout in
``scripts/update_installed.py``. Nothing is installed into a real location, so
these are fixture distribution tests, not installation or runtime evidence.
"""

import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

from test_status_persistence import tree
from test_status_tracking import clock, event, snapshot

REPO = Path(__file__).resolve().parent.parent
SCRIPT = REPO / "scripts" / "update_installed.py"
VALIDATOR = REPO / "scripts" / "validate_kit.py"
HELPER = Path("skills/sdlc-status/references/status_tracking.py")
GUIDE = Path("skills/sdlc-status/references/status-tracking.md")

# Loading the updater must not leave bytecode behind in the checkout.
_previous = sys.dont_write_bytecode
sys.dont_write_bytecode = True
try:
    _spec = importlib.util.spec_from_file_location("update_installed_distribution", SCRIPT)
    updater = importlib.util.module_from_spec(_spec)
    sys.modules["update_installed_distribution"] = updater
    _spec.loader.exec_module(updater)
finally:
    sys.dont_write_bytecode = _previous

LINK = re.compile(r"(?<!!)\[[^\]\n]*\]\(([^)\s]+)\)")
FENCE = re.compile(r"^\s*(```|~~~).*?^\s*\1[^\n]*$", re.MULTILINE | re.DOTALL)
ADAPTERS = ("generic", "opencode", "claude-code", "codex")


def targets(home):
    """The real Target layouts, computed from a temporary HOME only."""
    env = {"HOME": str(home), "XDG_CONFIG_HOME": str(Path(home) / ".config"),
           "XDG_STATE_HOME": str(Path(home) / ".local/state")}
    with mock.patch.dict(os.environ, env):
        os.environ.pop("CLAUDE_CONFIG_DIR", None)
        return updater.discover_targets()


def relocate(target, destination):
    """Copy exactly the files bundle_files maps for this target into destination."""
    mapping = updater.bundle_files(REPO, target)
    for rel, source in mapping.items():
        dest = Path(destination) / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, dest)
    return mapping


def read(rel):
    return (REPO / rel).read_text(encoding="utf-8")


def section(text, heading):
    match = re.search(rf"(?m)^## {re.escape(heading)}\s*$", text)
    if not match:
        raise AssertionError(f"missing section: {heading}")
    rest = text[match.end():]
    nxt = re.search(r"(?m)^## ", rest)
    return rest[: nxt.start()] if nxt else rest


class Distribution(unittest.TestCase):
    def setUp(self):
        holder = tempfile.TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        self.base = os.path.realpath(holder.name)
        self.layouts = {}
        for name, target in targets(self.base).items():
            root = Path(self.base, "bundles", name)
            root.mkdir(parents=True)
            self.layouts[name] = (root, relocate(target, root))

    def each(self):
        self.assertEqual(sorted(self.layouts), ["claude-code", "codex", "opencode"])
        for name, (root, mapping) in self.layouts.items():
            with self.subTest(target=name):
                yield root, mapping

    def test_helper_and_guide_are_in_the_source_mapping_and_copied(self):
        for root, mapping in self.each():
            for rel in (HELPER, GUIDE):
                self.assertIn(rel.as_posix(), mapping)
                self.assertTrue((root / rel).is_file(), rel)
                self.assertEqual((root / rel).read_bytes(), (REPO / rel).read_bytes())

    def test_relative_links_to_contracts_and_the_guide_resolve_inside_the_tree(self):
        for root, _ in self.each():
            real_root = root.resolve()
            files = sorted((root / "skills").glob("*/SKILL.md"))
            files += sorted((root / "skills").glob("*/references/*.md"))
            self.assertEqual(len(list((root / "skills").glob("*/SKILL.md"))), 6)
            checked = guide_links = 0
            for path in files:
                text = FENCE.sub("", path.read_text(encoding="utf-8"))
                for raw in LINK.findall(text):
                    target = raw.split("#", 1)[0]
                    if not target or re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", target):
                        continue
                    if "contracts/" not in target and "status-tracking" not in target:
                        continue
                    self.assertFalse(os.path.isabs(target), (path, raw))
                    resolved = (path.parent / target).resolve()
                    resolved.relative_to(real_root)  # raises if it escapes the tree
                    self.assertTrue(resolved.is_file(), (path.relative_to(root), raw))
                    checked += 1
                    guide_links += "status-tracking.md" in target
            self.assertGreaterEqual(checked, 12)
            self.assertGreaterEqual(guide_links, 5)

    def test_no_checkout_relative_paths_in_copied_skills(self):
        for root, _ in self.each():
            for path in (root / "skills").rglob("*.md"):
                text = path.read_text(encoding="utf-8")
                self.assertNotIn(str(REPO), text, path)
                self.assertNotIn("/Users/", text, path)

    def test_relocated_bundle_validates(self):
        for root, _ in self.each():
            done = subprocess.run([sys.executable, "-B", str(VALIDATOR), str(root)],
                                  cwd=self.base, capture_output=True, text=True)
            self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
            self.assertEqual(done.stdout + done.stderr, "")

    def run_helper(self, root, cwd, *args, stdin=None):
        return subprocess.run([sys.executable, "-I", "-B", str(root / HELPER), *args],
                              cwd=cwd, input=stdin, capture_output=True, text=True)

    def test_relocated_helper_runs_from_an_unrelated_directory(self):
        for root, _ in self.each():
            work = Path(self.base, "work-" + root.name)
            feature = work / "my feature"
            elsewhere = work / "unrelated cwd"
            feature.mkdir(parents=True)
            elsewhere.mkdir()
            snap = work / "snapshot.json"
            snap.write_text(json.dumps(snapshot()), encoding="utf-8")
            start = event("phase_start", "e1", run="r", clock=clock())
            bundle_before = tree(root)

            absent = self.run_helper(root, elsewhere, "read", str(feature), "--feature-id", "x")
            self.assertEqual(absent.returncode, 0, absent.stderr)
            out = json.loads(absent.stdout)
            self.assertEqual(out["result"], "absent")
            self.assertIsNone(out["record"])
            self.assertEqual(os.listdir(feature), [])

            created = self.run_helper(
                root, elsewhere, "write", str(feature), "--feature-id", "x",
                "--snapshot", str(snap), "--event", "-", stdin=json.dumps(start))
            self.assertEqual(created.returncode, 0, created.stderr)
            self.assertEqual(json.loads(created.stdout)["result"], "created")
            self.assertEqual(os.listdir(feature), ["status.json"])

            valid = self.run_helper(root, elsewhere, "read", str(feature), "--feature-id", "x")
            self.assertEqual(valid.returncode, 0, valid.stderr)
            loaded = json.loads(valid.stdout)
            self.assertEqual(loaded["result"], "valid")
            self.assertEqual([e["event_id"] for e in loaded["record"]["events"]], ["e1"])
            self.assertEqual(loaded["record"], json.loads((feature / "status.json").read_text()))

            self.assertEqual(os.listdir(elsewhere), [])
            self.assertEqual(sorted(os.listdir(work)), ["my feature", "snapshot.json", "unrelated cwd"])
            self.assertEqual(tree(root), bundle_before)
            leftovers = [p for p in root.rglob("*") if p.suffix == ".pyc" or p.name == "__pycache__"]
            self.assertEqual(leftovers, [])

    def test_read_without_status_json_reports_absent_and_creates_nothing(self):
        for root, _ in self.each():
            feature = Path(self.base, "empty-" + root.name, "feature")
            feature.mkdir(parents=True)
            before = tree(feature.parent)
            bundle_before = tree(root)
            done = self.run_helper(root, self.base, "read", str(feature), "--feature-id", "x")
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertEqual(json.loads(done.stdout)["result"], "absent")
            self.assertEqual(tree(feature.parent), before)
            self.assertEqual(tree(root), bundle_before)


class CheckoutIsUntouched(unittest.TestCase):
    def test_building_fixtures_leaves_no_bytecode_under_skills(self):
        stray = [p for p in (REPO / "skills").rglob("*") if p.suffix == ".pyc"]
        self.assertEqual(stray, [])


class AdapterTrackingSection(unittest.TestCase):
    def test_each_adapter_states_capabilities_limits_and_fallbacks(self):
        for name in ADAPTERS:
            with self.subTest(adapter=name):
                body = section(read(f"adapters/{name}.md"), "Status tracking")
                low = body.lower()
                self.assertIn("(../contracts/artifacts.md#feature-status-tracking)", body)
                self.assertIn("(../contracts/lifecycle.md#tracking-write-exception)", body)
                self.assertIn("(../skills/sdlc-status/references/status-tracking.md)", body)
                for needle in ("`status.json`", "clock", "telemetry", "python3",
                               "atomic", "permitted write", "tracking unavailable"):
                    self.assertIn(needle, low)
                self.assertRegex(low, r"never invent|not invent|do not invent")
                self.assertRegex(low, r"unknown[^.]*reason")
                self.assertRegex(low, r"never install")
                self.assertRegex(low, r"bypass[^.]*denied|denied[^.]*bypass")
                self.assertRegex(low, r"record only exposed observations[^.]*never[^.]*requested or assumed model")
                self.assertRegex(low, r"no native[^.]*(support|telemetry)[^.]*claimed")
                self.assertRegex(low, r"runtime behavior[^.]*untested|untested[^.]*runtime")
                for claim in ("natively supports", "supports tracking natively", "exposes token"):
                    self.assertNotIn(claim, low)

    def test_adapters_do_not_restate_the_record_shape(self):
        for name in ADAPTERS:
            body = section(read(f"adapters/{name}.md"), "Status tracking")
            for field in ("schema_version", "gate_success", "overlaps_with", "event_id"):
                self.assertNotIn(field, body, name)


class OverviewDocs(unittest.TestCase):
    def check(self, text, where):
        low = " ".join(text.lower().split())
        for needle in ("`status.json`", "supporting file", "not a sixth canonical",
                       "never proof of verification", "status never writes",
                       "prospective", "single-writer", "standard-library python"):
            self.assertIn(needle, low, f"{where}: {needle}")
        self.assertRegex(low, r"no (inferred|reconstructed) history|never reconstruct")
        self.assertRegex(low, r"unknown[^.]*(reason|never zero)|never invent")
        self.assertRegex(low, r"concurrent writers[^.]*unsupported|unsupported[^.]*concurrent")
        self.assertRegex(low, r"crash[- ]durab")
        self.assertRegex(low, r"tracking unavailable")
        self.assertNotRegex(low, r"(always|guarantees?) (persist|crash)")

    def test_readme_states_the_record_and_its_limits(self):
        self.check(section(read("README.md"), "Feature status tracking"), "README.md")

    def test_prd_states_the_record_and_its_limits(self):
        prd = read("docs/prd/portable-sdlc-kit.md")
        match = re.search(r"(?ms)^### 6\.8 Feature status tracking\s*$(.*?)(?=^## )", prd)
        self.assertIsNotNone(match, "missing PRD section 6.8")
        self.check(match.group(1), "PRD 6.8")
        ids = re.findall(r"(?m)^\| (FR-\d+) \|", prd)
        self.assertEqual(len(ids), len(set(ids)))


if __name__ == "__main__":
    unittest.main()
