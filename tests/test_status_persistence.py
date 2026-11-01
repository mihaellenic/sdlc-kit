"""Filesystem persistence and CLI tests; all writes stay in temporary fixtures."""

import contextlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

from test_status_tracking import PATH, clock, event, snapshot, tracking


def tree(root):
    """Names, kinds, and bytes beneath root without following links."""
    found = {}
    for base, dirs, files in os.walk(root):
        for name in dirs + files:
            path = os.path.join(base, name)
            rel = os.path.relpath(path, root)
            if os.path.islink(path):
                found[rel] = ("link", os.readlink(path))
            elif os.path.isfile(path):
                found[rel] = ("file", Path(path).read_bytes())
            else:
                found[rel] = ("dir", None)
    return found


class Persistence(unittest.TestCase):
    def setUp(self):
        holder = tempfile.TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        self.root = os.path.realpath(holder.name)
        self.dir = os.path.join(self.root, "my feature")
        os.mkdir(self.dir)
        self.target = os.path.join(self.dir, "status.json")
        self.start = event("phase_start", "e1", run="r", clock=clock())

    def write(self, ev=None, snap=True, feature="feature", directory=None):
        return tracking.write_status(self.dir if directory is None else directory, feature,
                                     snapshot() if snap else None, ev)

    def temps(self):
        return [n for n in os.listdir(self.dir) if n != "status.json"]

    def test_creates_then_appends_preserving_history_without_duplicates(self):
        self.assertEqual(self.write()["result"], "created")
        self.assertEqual(self.write(self.start)["result"], "updated")
        first = Path(self.target).read_bytes()
        self.assertEqual(self.write(self.start)["result"], "unchanged")
        self.assertEqual(Path(self.target).read_bytes(), first)
        later = event("phase_end", "e2", run="r", clock=clock(3), completion="draft",
                      validation_outcome=None, reason="done", evidence_refs=[])
        self.write(later, snap=False)
        record = json.loads(Path(self.target).read_text())
        self.assertEqual([e["event_id"] for e in record["events"]], ["e1", "e2"])
        self.assertEqual(self.temps(), [])
        self.assertEqual(tracking.read_status(self.dir, "feature")["record"], record)

    def test_absent_requires_snapshot_and_does_not_create(self):
        with self.assertRaises(tracking.TrackingError):
            self.write(self.start, snap=False)
        self.assertEqual(tree(self.root), {"my feature": ("dir", None)})
        with self.assertRaises(tracking.TrackingError):
            self.write(directory=os.path.join(self.root, "missing"))
        self.assertEqual(os.listdir(self.root), ["my feature"])

    def test_read_is_side_effect_free_and_discloses_absence(self):
        before = tree(self.root)
        result = tracking.read_status(self.dir, "feature")
        self.assertEqual(result["result"], "absent")
        self.assertIsNone(result["record"])
        self.assertEqual(tracking.read_status(os.path.join(self.root, "none"), "feature")["result"],
                         "absent")
        self.assertEqual(tree(self.root), before)

    def test_rejected_targets_are_never_overwritten(self):
        self.write()
        good = Path(self.target).read_text()
        bad = {"malformed": "{not json",
               "duplicate": '{"schema_version":1,"schema_version":1}',
               "nan": '{"schema_version": NaN}',
               "version": good.replace('"schema_version": 1', '"schema_version": 2'),
               "identity": good.replace('"feature_id": "feature"', '"feature_id": "other"'),
               "unknown": good[:-2] + ', "extra": 1}\n'}
        for name, text in bad.items():
            Path(self.target).write_text(text)
            for call in (lambda: self.write(self.start), lambda: tracking.read_status(self.dir, "feature")):
                with self.subTest(name), self.assertRaises(tracking.TrackingError):
                    call()
            self.assertEqual(Path(self.target).read_text(), text)
            self.assertEqual(self.temps(), [])
        Path(self.target).write_bytes(b"\xff\xfe")
        with self.assertRaises(tracking.TrackingError):
            self.write(self.start)

    def test_symlink_and_nonregular_destinations_are_refused(self):
        outside = os.path.join(self.root, "outside.json")
        Path(outside).write_text("keep")
        os.symlink(outside, self.target)
        for call in (self.write, lambda: tracking.read_status(self.dir, "feature")):
            with self.assertRaises(tracking.TrackingError):
                call()
        self.assertEqual(Path(outside).read_text(), "keep")
        self.assertTrue(os.path.islink(self.target))
        os.unlink(self.target)
        os.mkdir(self.target)
        with self.assertRaises(tracking.TrackingError):
            self.write()
        self.assertTrue(os.path.isdir(self.target))
        self.assertEqual(self.temps(), [])

    def test_symlinked_feature_directory_or_component_is_refused(self):
        link = os.path.join(self.root, "link")
        os.symlink(self.dir, link)
        nested = os.path.join(link, "child")
        for directory in (link, nested):
            with self.assertRaises(tracking.TrackingError):
                self.write(directory=directory)
            with self.assertRaises(tracking.TrackingError):
                tracking.read_status(directory, "feature")
        self.assertEqual(self.temps(), [])

    def test_relative_and_traversal_paths_are_bound_to_selected_directory(self):
        cwd = os.getcwd()
        self.addCleanup(os.chdir, cwd)
        os.chdir(self.root)
        self.assertEqual(self.write(directory="my feature")["result"], "created")
        self.assertTrue(os.path.isfile(self.target))
        for bad in ("", "my feature/../my feature"):
            with self.assertRaises(tracking.TrackingError):
                self.write(directory=bad)
        self.assertEqual(sorted(os.listdir(self.root)), ["my feature"])

    def test_failures_preserve_previous_bytes_and_clean_only_owned_temps(self):
        self.write()
        before = Path(self.target).read_bytes()
        stranger = os.path.join(self.dir, ".status.json.other.tmp")
        Path(stranger).write_text("unrelated")
        real_open = os.open

        def temp_open(path, *args, **kwargs):
            if str(path).startswith(".status.json."):
                raise OSError("no temp")
            return real_open(path, *args, **kwargs)

        failures = [
            ("rename", {"side_effect": OSError("boom")}),
            ("write", {"side_effect": OSError("full")}),
            ("fsync", {"side_effect": OSError("sync")}),
            ("open", {"side_effect": temp_open}),
        ]
        for op, kwargs in failures:
            with self.subTest(op=op, kwargs=kwargs), contextlib.ExitStack() as outer:
                outer.enter_context(mock.patch.object(tracking, "_flags", return_value=tracking._flags()))
                mocked = outer.enter_context(mock.patch.object(tracking.os, op, **kwargs))
                with self.assertRaises(tracking.TrackingError):
                    self.write(self.start)
                self.assertTrue(mocked.called, "injected operation was not reached")
            self.assertEqual(Path(self.target).read_bytes(), before)
            self.assertEqual(self.temps(), [".status.json.other.tmp"])
            self.assertEqual(Path(stranger).read_text(), "unrelated")
        with mock.patch.object(tracking.json, "dumps", side_effect=TypeError("bad")) as dumps:
            with self.assertRaises(tracking.TrackingError):
                self.write(self.start)
        self.assertTrue(dumps.called)
        self.assertEqual(Path(self.target).read_bytes(), before)
        self.assertEqual(self.temps(), [".status.json.other.tmp"])

    def test_zero_byte_write_errors_instead_of_looping(self):
        self.write()
        before = Path(self.target).read_bytes()

        # A bounded sequence: the old retry loop would reach the second item.
        with mock.patch.object(tracking, "_flags", return_value=tracking._flags()), \
                mock.patch.object(tracking.os, "write", side_effect=[0, OSError("retried")]) as write:
            with self.assertRaises(tracking.TrackingError) as caught:
                self.write(self.start)
        self.assertEqual(write.call_count, 1)
        self.assertIn("zero-byte", str(caught.exception))
        self.assertEqual(Path(self.target).read_bytes(), before)
        self.assertEqual(self.temps(), [])

    def test_oversized_serialized_record_is_rejected_before_replace(self):
        self.write()
        before = Path(self.target).read_bytes()
        with mock.patch.object(tracking, "LIMIT", len(before) + 10), \
                mock.patch.object(tracking, "_flags", return_value=tracking._flags()), \
                mock.patch.object(tracking.os, "rename", wraps=tracking.os.rename) as rename:
            with self.assertRaises(tracking.TrackingError):
                self.write(self.start)
            rename.assert_not_called()
            self.assertEqual(tracking.read_status(self.dir, "feature")["result"], "valid")
        self.assertEqual(Path(self.target).read_bytes(), before)
        self.assertEqual(self.temps(), [])

    def test_stdin_input_is_bounded_like_file_input(self):
        class Stdin:
            sizes = []

            def read(self, size=-1):
                self.sizes.append(size)
                return "[" + " " * (size if size > 0 else 10**6) + "]"

        with mock.patch.object(tracking, "LIMIT", 50), mock.patch.object(tracking.sys, "stdin", Stdin()):
            with self.assertRaises(tracking.TrackingError):
                tracking._json_input("-")
        self.assertEqual(Stdin.sizes, [51])

    def test_invalid_event_leaves_record_and_directory_unchanged(self):
        self.write()
        before = tree(self.root)
        bad = dict(self.start, run_id="")
        with self.assertRaises(tracking.TrackingError):
            self.write(bad)
        conflict = dict(self.start, phase="verify")
        self.write(self.start)
        with self.assertRaises(tracking.TrackingError):
            self.write(conflict)
        self.assertNotEqual(tree(self.root), before)
        record = json.loads(Path(self.target).read_text())
        self.assertEqual(len(record["events"]), 1)

    def test_missing_capability_is_unavailable_not_unsafe_fallback(self):
        with mock.patch.object(tracking.os, "supports_dir_fd", set()):
            with self.assertRaises(tracking.TrackingError) as caught:
                self.write()
        self.assertIn("unavailable", str(caught.exception))
        self.assertEqual(os.listdir(self.dir), [])
        with mock.patch.object(tracking.os, "O_NOFOLLOW", 0, create=True):
            with self.assertRaises(tracking.TrackingError):
                tracking.read_status(self.dir, "feature")

    def test_unwritable_directory_preserves_previous_bytes(self):
        self.write()
        before = Path(self.target).read_bytes()
        with mock.patch.object(tracking, "_flags", return_value=tracking._flags()), \
                mock.patch.object(tracking.os, "open", side_effect=PermissionError("denied")) as opened:
            with self.assertRaises(tracking.TrackingError):
                self.write(self.start)
        self.assertTrue(opened.called)
        self.assertEqual(Path(self.target).read_bytes(), before)


class CommandLine(unittest.TestCase):
    def setUp(self):
        holder = tempfile.TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        self.root = os.path.realpath(holder.name)
        self.cwd = os.path.join(self.root, "elsewhere dir")
        self.dir = os.path.join(self.root, "a feature")
        os.mkdir(self.cwd)
        os.mkdir(self.dir)

    def run_cli(self, *args, stdin=None):
        return subprocess.run([sys.executable, "-I", "-B", str(PATH), *args], cwd=self.cwd,
                              input=stdin, capture_output=True, text=True)

    def test_read_absent_and_valid_create_nothing_including_bytecode(self):
        bundle = PATH.parent
        before_bundle, before_root = tree(bundle), tree(self.root)
        done = self.run_cli("read", self.dir, "--feature-id", "f")
        self.assertEqual(done.returncode, 0, done.stderr)
        out = json.loads(done.stdout)
        self.assertEqual(out["result"], "absent")
        self.assertIn("not initialized", out["note"])
        self.assertEqual(tree(bundle), before_bundle)
        self.assertEqual(tree(self.root), before_root)

    def test_write_event_stdin_and_read_roundtrip(self):
        snap = Path(self.root, "snap.json")
        snap.write_text(json.dumps(snapshot()))
        ev = event("phase_start", "e1", run="r", clock=clock())
        args = ("write", self.dir, "--feature-id", "f", "--snapshot", str(snap), "--event", "-")
        first = self.run_cli(*args, stdin=json.dumps(ev))
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertEqual(json.loads(first.stdout)["result"], "created")
        again = self.run_cli(*args, stdin=json.dumps(ev))
        self.assertEqual(json.loads(again.stdout)["result"], "unchanged")
        read = self.run_cli("read", self.dir, "--feature-id", "f")
        self.assertEqual(json.loads(read.stdout)["result"], "valid")
        self.assertEqual(sorted(os.listdir(self.dir)), ["status.json"])

    def test_cli_failures_exit_nonzero_without_writing(self):
        bad = self.run_cli("write", self.dir, "--feature-id", "f", "--event", "-", stdin="{oops")
        self.assertEqual(bad.returncode, 2)
        self.assertIn("error", bad.stderr.lower())
        self.assertEqual(os.listdir(self.dir), [])
        missing = self.run_cli("write", self.dir, "--feature-id", "f")
        self.assertEqual(missing.returncode, 2)
        self.assertEqual(os.listdir(self.dir), [])


if __name__ == "__main__":
    unittest.main()
