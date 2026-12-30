"""Regression tests for the promotion gate using a complete isolated fixture."""
import json
from pathlib import Path
import shutil
import tempfile
import unittest

import release

ROOT = Path(__file__).resolve().parents[2]


class ReleaseTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        shutil.copytree(ROOT / "wealthfolio", self.root / "wealthfolio")
        shutil.copytree(ROOT / "release/wealthfolio", self.root / "release/wealthfolio")
        self.live = self.root / "wealthfolio"
        self.stage = self.root / "release/wealthfolio"
        self.original = self.snapshot()
        self.ingress_candidate = release.plan(self.root)
        self.saved_candidate = self.stage / "candidate.yaml"
        self.saved_config = self.saved_candidate.read_text()
        self.saved_docker = (self.stage / "Dockerfile").read_text()
        self.candidate_core = {name: release.stage_path(self.root, name).read_bytes() for name in release.FILES}
        # The fixture must start at the actual currently live release. In a pending candidate,
        # reset staging to live for tests so a real candidate doesn't alter test assumptions.
        for filename in release.release_files(release.read_config(self.live / "config.yaml")):
            shutil.copyfile(self.live / filename, release.stage_path(self.root, filename))
        self.old = release.plan(self.root)["version"]
        major, minor, patch = release.version(self.old)
        self.new = f"{major}.{minor}.{patch+1}"

    def tearDown(self):
        self.temp.cleanup()

    def snapshot(self):
        return {p.name: p.read_bytes() for p in self.live.iterdir() if p.is_file()}

    def stage_next(self):
        for name in ("config.yaml", "Dockerfile", "CHANGELOG.md", "DOCS.md", "README.md"):
            path = release.stage_path(self.root, name)
            path.write_text(path.read_text().replace(self.old, self.new))

    def test_ingress_candidate_and_no_public_port(self):
        if not self.ingress_candidate["pending"]:
            self.skipTest("No pending Ingress release")
        self.saved_candidate.write_text(self.saved_config)
        (self.stage / "Dockerfile").write_text(self.saved_docker)
        self.assertTrue(release.plan(self.root)["pending"])
        self.assertEqual(self.original, self.snapshot())
        self.saved_candidate.write_text(self.saved_config + '\nports:\n  8088/tcp: 8088\n')
        with self.assertRaises(ValueError):
            release.plan(self.root)

    def test_real_ingress_candidate_promotion(self):
        if not self.ingress_candidate["pending"]:
            self.skipTest("No pending Ingress release")
        for name, content in self.candidate_core.items():
            release.stage_path(self.root, name).write_bytes(content)
        state = release.plan(self.root)
        release.promote(self.root, state["version"], "sha256:" + "d"*64, "b"*40, "123")
        self.assertFalse(release.plan(self.root)["pending"])
        self.assertTrue(release.read_config(self.live / "config.yaml")["ingress"])
        for name in release.INGRESS_FILES:
            self.assertEqual((self.live / name).read_bytes(), release.stage_path(self.root, name).read_bytes())

    def test_current_noop(self):
        self.assertFalse(release.plan(self.root)["pending"])
        self.assertEqual(self.original, self.snapshot())

    def test_same_version_mutation_is_rejected(self):
        (self.stage / "run.sh").write_text("changed")
        with self.assertRaises(ValueError):
            release.plan(self.root)
        self.assertEqual(self.original, self.snapshot())

    def test_candidate_does_not_change_live(self):
        self.stage_next()
        state = release.plan(self.root)
        self.assertTrue(state["pending"])
        self.assertEqual(state["version"], self.new)
        self.assertEqual(self.original, self.snapshot())

    def test_wrong_version_or_digest_leaves_live_untouched(self):
        self.stage_next()
        for v, digest in [(self.old, "sha256:" + "a"*64), (self.new, "invalid")]:
            with self.assertRaises(ValueError):
                release.promote(self.root, v, digest, "b"*40, "123")
            self.assertEqual(self.original, self.snapshot())

    def test_valid_proof_promotes_exact_candidate(self):
        self.stage_next()
        digest = "sha256:" + "c"*64
        release.promote(self.root, self.new, digest, "b"*40, "123")
        self.assertFalse(release.plan(self.root)["pending"])
        for name in release.FILES:
            self.assertEqual((self.live / name).read_bytes(), release.stage_path(self.root, name).read_bytes())
        receipt = json.loads((self.stage / "current.json").read_text())
        self.assertEqual(receipt["version"], self.new)
        self.assertEqual(receipt["digest"], digest)
        with self.assertRaises(ValueError):
            release.promote(self.root, self.new, digest, "b"*40, "123")

    def test_version_downgrade(self):
        (self.stage / "candidate.yaml").write_text((self.stage / "candidate.yaml").read_text().replace(self.old, "0.0.0"))
        with self.assertRaises(ValueError):
            release.plan(self.root)
        self.assertEqual(self.original, self.snapshot())


if __name__ == "__main__":
    unittest.main()
