"""
Unit tests for builder/pandoc.py.
"""

import unittest
from pathlib import Path

from src.builder.pandoc import build_pandoc_command


class TestPandoc(unittest.TestCase):
    def test_build_pandoc_command(self):
        script_dir = Path(__file__).parent.parent.resolve()
        output_dir = Path("output")
        input_md = Path("output/combined_docs.md")

        cmd_letter = build_pandoc_command(
            "pdf-letter", input_md, output_dir, "Dart Docs", script_dir
        )
        self.assertIn("pandoc", cmd_letter)
        self.assertIn("--pdf-engine=typst", cmd_letter)
        self.assertIn("papersize=us-letter", cmd_letter[cmd_letter.index("-V") + 1])
        self.assertIn("--lua-filter", cmd_letter)
        lua_filter_idx = cmd_letter.index("--lua-filter") + 1
        filter_path = Path(cmd_letter[lua_filter_idx])
        self.assertTrue(
            filter_path.exists(), f"Lua filter path {filter_path} should exist"
        )

        cmd_a4 = build_pandoc_command(
            "pdf-a4", input_md, output_dir, "Dart Docs", script_dir
        )
        self.assertIn("pandoc", cmd_a4)
        self.assertIn("papersize=a4", cmd_a4[cmd_a4.index("-V") + 1])
        self.assertIn("--lua-filter", cmd_a4)

        cmd_epub = build_pandoc_command(
            "epub", input_md, output_dir, "Dart Docs", script_dir
        )
        self.assertIn("pandoc", cmd_epub)
        self.assertIn("output/dart-docs.epub", cmd_epub)


if __name__ == "__main__":
    unittest.main()
