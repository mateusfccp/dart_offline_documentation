"""
Unit tests for builder/assembler.py.
"""

import tempfile
import unittest
from pathlib import Path

from src.builder.assembler import build_combined_markdown, collect_markdown_files


class TestAssembler(unittest.TestCase):
    def test_collect_and_build(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            tmppath = Path(tmpdir)
            content_root = tmppath / "src/content"
            content_root.mkdir(parents=True)

            # Create mock markdown files
            f1 = content_root / "overview.md"
            f1.write_text(
                "---\ntitle: Overview\n---\n# Overview Page", encoding="utf-8"
            )

            sec_dir = content_root / "language"
            sec_dir.mkdir()
            f2 = sec_dir / "variables.md"
            f2.write_text(
                "---\ntitle: Variables\n---\n# Variables Page", encoding="utf-8"
            )

            files = collect_markdown_files(content_root, ["overview.md", "language"])
            self.assertIn(f1.resolve(), files)
            self.assertIn(f2.resolve(), files)

            out_file = tmppath / "combined.md"
            build_combined_markdown(files, content_root, out_file, is_multi_module=True)
            self.assertTrue(out_file.exists())

            combined_text = out_file.read_text(encoding="utf-8")
            self.assertIn("Overview Page", combined_text)
            self.assertIn("Variables Page", combined_text)
            self.assertIn("# Language {#doc-module-language}", combined_text)


if __name__ == "__main__":
    unittest.main()
