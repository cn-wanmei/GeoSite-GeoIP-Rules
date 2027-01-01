#!/usr/bin/env python3
"""Regression tests: cleanup must never delete an arbitrary directory.

Covers the manifest-controlled build_id traversal / absolute path in
stage_raw, rollback with an arbitrary staging root or traversing
build_id, pre-planted symlinks at staging/backup/target paths in the
atomic writers, and safe_rmtree's root/outside/symlink refusals.
Synthetic fixtures only.
"""
from __future__ import annotations

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import stage_raw  # noqa: E402
from internal_snapshot import (  # noqa: E402
    resolve_client_output_dir, safe_rmtree, write_client_outputs)
from generate_egern_rules import resolve_internal_output_dir  # noqa: E402


def make_internal(root: Path, build_id: str) -> tuple[Path, Path]:
    internal = root / "out" / "internal"
    staging = internal / "raw-staging"
    (staging / "versions").mkdir(parents=True)
    for client in stage_raw.CLIENTS:
        client_dir = internal / client
        client_dir.mkdir(parents=True)
        (client_dir / "product-manifest.json").write_text(json.dumps(
            {"public_export": False, "build_id": build_id}),
            encoding="utf-8")
        (client_dir / "payload.yaml").write_text("payload: []\n",
                                                encoding="utf-8")
    return internal, staging


class StageRawTraversalTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.victim = self.root / "victim"
        self.victim.mkdir()
        (self.victim / "keep.txt").write_text("keep", encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def test_manifest_build_id_traversal_refused(self):
        internal, staging = make_internal(
            self.root, "../../../../victim")
        with self.assertRaisesRegex(ValueError, "build_id"):
            stage_raw.stage(internal, staging)
        self.assertTrue((self.victim / "keep.txt").is_file())

    def test_manifest_build_id_absolute_refused(self):
        internal, staging = make_internal(self.root, str(self.victim))
        with self.assertRaisesRegex(ValueError, "build_id"):
            stage_raw.stage(internal, staging)
        self.assertTrue((self.victim / "keep.txt").is_file())

    def test_rollback_traversal_and_arbitrary_root_refused(self):
        internal, staging = make_internal(self.root, "build-1")
        with self.assertRaisesRegex(ValueError, "build_id"):
            stage_raw.rollback(staging, "../../victim")
        # Arbitrary staging root (not .../internal/raw-staging): the
        # fixed client names under it must not be deleted.
        (self.victim / "mihomo").mkdir()
        (self.victim / "mihomo" / "keep").write_text("x", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "raw-staging"):
            stage_raw.rollback(self.victim, "build-1")
        self.assertTrue((self.victim / "mihomo" / "keep").is_file())

    def test_staging_symlink_refused(self):
        internal, staging = make_internal(self.root, "build-1")
        staging.rmdir() if not any(staging.iterdir()) else None
        # replace versions-bearing staging with a symlink to victim tree
        import shutil
        shutil.rmtree(staging)
        fake = self.root / "fake"
        (fake / "versions").mkdir(parents=True)
        staging.symlink_to(fake, target_is_directory=True)
        with self.assertRaisesRegex(ValueError, "symlink"):
            stage_raw.stage(internal, staging)
        self.assertTrue((self.victim / "keep.txt").is_file())

    def test_normal_stage_and_rollback_still_work(self):
        internal, staging = make_internal(self.root, "build-1")
        result = stage_raw.stage(internal, staging)
        self.assertEqual(result["build_id"], "build-1")
        rolled = stage_raw.rollback(staging, "build-1")
        self.assertEqual(rolled["build_id"], "build-1")


class SafeRmtreeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_refuses_root_parent_outside_and_symlink(self):
        parent = self.root / "internal"
        parent.mkdir()
        outside = self.root / "outside"
        outside.mkdir()
        (outside / "keep").write_text("x", encoding="utf-8")
        with self.assertRaises(ValueError):
            safe_rmtree(Path("/"), expected_parent=parent)
        with self.assertRaises(ValueError):
            safe_rmtree(parent, expected_parent=parent)
        with self.assertRaises(ValueError):
            safe_rmtree(outside, expected_parent=parent)
        link = parent / ".egern-staging-1"
        link.symlink_to(outside, target_is_directory=True)
        with self.assertRaisesRegex(ValueError, "symlink"):
            safe_rmtree(link, expected_parent=parent)
        self.assertTrue((outside / "keep").is_file())

    def test_refuses_unexpected_name_and_deletes_expected(self):
        parent = self.root / "internal"
        keep = parent / "important"
        keep.mkdir(parents=True)
        with self.assertRaises(ValueError):
            safe_rmtree(keep, expected_parent=parent,
                        name_pattern=r"\.egern-(?:staging|previous)-\d+")
        self.assertTrue(keep.is_dir())
        stale = parent / f".egern-staging-{os.getpid()}"
        stale.mkdir()
        safe_rmtree(stale, expected_parent=parent,
                    name_pattern=r"\.egern-(?:staging|previous)-\d+")
        self.assertFalse(stale.exists())


class AtomicWriterSymlinkTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.victim = self.root / "victim"
        self.victim.mkdir()
        (self.victim / "keep.txt").write_text("keep", encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def test_symlinked_internal_dir_refused(self):
        out = self.root / "out"
        out.mkdir()
        (out / "internal").symlink_to(self.victim, target_is_directory=True)
        with self.assertRaisesRegex(ValueError, "symlink"):
            resolve_client_output_dir(out, "mihomo")
        with self.assertRaisesRegex(ValueError, "symlink"):
            resolve_internal_output_dir(out)
        self.assertTrue((self.victim / "keep.txt").is_file())

    def test_traversing_client_name_refused(self):
        with self.assertRaisesRegex(ValueError, "client"):
            resolve_client_output_dir(self.root / "out", "../../victim")

    def test_preplanted_staging_symlink_refused(self):
        out = self.root / "out"
        internal = out / "internal"
        internal.mkdir(parents=True)
        staging = internal / f".mihomo-staging-{os.getpid()}"
        staging.symlink_to(self.victim, target_is_directory=True)
        manifest = {"build_id": "b1", "generated_at": "2027-01-01T00:00:00Z",
                    "sources": []}
        with self.assertRaisesRegex(ValueError, "symlink"):
            write_client_outputs(out, "mihomo", {"a.yaml": b"x\n"}, {},
                                 manifest, b"{}", [], {})
        self.assertTrue((self.victim / "keep.txt").is_file())

    def test_traversing_output_file_name_refused(self):
        out = self.root / "out"
        manifest = {"build_id": "b1", "generated_at": "2027-01-01T00:00:00Z",
                    "sources": []}
        with self.assertRaisesRegex(ValueError, "file name"):
            write_client_outputs(out, "mihomo",
                                 {"../victim/evil.yaml": b"x\n"}, {},
                                 manifest, b"{}", [], {})
        self.assertFalse((self.victim / "evil.yaml").exists())


if __name__ == "__main__":
    unittest.main()
