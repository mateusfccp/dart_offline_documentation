"""
Unit tests for builder/repo.py.
"""

import tempfile
import unittest
from pathlib import Path

from src.builder.repo import sync_assets, sync_includes


class TestRepo(unittest.TestCase):
    def test_sync_includes(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            tmppath = Path(tmpdir)
            repo_dir = tmppath / "site-www"
            cache_includes = repo_dir / "src/_includes"
            cache_includes.mkdir(parents=True)

            (cache_includes / "sample.html").write_text(
                "<p>Hello</p>", encoding="utf-8"
            )

            script_dir = tmppath / "script"
            script_dir.mkdir()

            sync_includes(repo_dir, script_dir)

            synced_file = script_dir / ".cache/src_includes/sample.html"
            self.assertTrue(synced_file.exists())
            self.assertEqual(synced_file.read_text(encoding="utf-8"), "<p>Hello</p>")

    def test_sync_assets(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            tmppath = Path(tmpdir)
            repo_dir = tmppath / "site-www"
            cache_assets = repo_dir / "site/web/assets"
            cache_assets.mkdir(parents=True)

            (cache_assets / "logo.png").write_bytes(b"PNGDATA")

            script_dir = tmppath / "script"
            script_dir.mkdir()

            sync_assets(repo_dir, script_dir)

            synced_file = script_dir / ".cache/src_assets/logo.png"
            self.assertTrue(synced_file.exists())
            self.assertEqual(synced_file.read_bytes(), b"PNGDATA")


if __name__ == "__main__":
    unittest.main()
