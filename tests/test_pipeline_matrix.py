"""
Tests for decoupled Pandoc filter pipeline matrix (Typst vs EPUB/HTML).
"""

import subprocess
import unittest
from pathlib import Path


class TestPipelineMatrix(unittest.TestCase):
    """Matrix tests ensuring Typst and EPUB pipelines function independently."""

    def setUp(self):
        self.project_root = Path(__file__).resolve().parent.parent
        self.typst_filter = self.project_root / "src" / "filters" / "typst.lua"
        self.epub_filter = self.project_root / "src" / "filters" / "epub.lua"
        self.main_filter = self.project_root / "src" / "filters" / "main.lua"

    def test_filters_exist(self):
        """Ensure all filter pipeline entry points exist."""
        self.assertTrue(self.typst_filter.exists(), "typst.lua exists")
        self.assertTrue(self.epub_filter.exists(), "epub.lua exists")
        self.assertTrue(self.main_filter.exists(), "main.lua exists")

    def test_typst_pipeline_transforms(self):
        """Ensure Typst filter pipeline produces proper Typst AST structures."""
        cmd = [
            "pandoc",
            "-f",
            "markdown",
            "-t",
            "typst",
            "--lua-filter",
            str(self.typst_filter),
        ]
        input_md = (
            "## Intro {#doc-intro}\n\n"
            "* [Package](https://pub.dev/packages/characters)\n"
            "* [Language Tour](#doc-language)\n"
            "* [`$DART_DATA_HOME/install/bin` directory](#doc-intro)\n"
            "* Follow @dart_lang\n\n"
            "::: {.callout .callout-tip}\n**Tip** Use this!\n:::\n\n"
            '```{.dart title="bin/cli.dart" highlightLines="1,4"}\n'
            "import 'package:cli/cli.dart';\n\n"
            "void main(List<String> args) {\n"
            "  print('Hello');\n"
            "}\n"
            "```\n"
        )
        res = subprocess.run(
            cmd, input=input_md, capture_output=True, text=True, check=False
        )
        self.assertEqual(res.returncode, 0, f"Pandoc failed: {res.stderr}")
        self.assertIn('#link("https://pub.dev/packages/characters")', res.stdout)
        self.assertIn("#link(<doc-language>)", res.stdout)
        self.assertIn(
            "#link(<doc-intro>)[\\$DART\\_DATA\\_HOME/install/bin directory ]",
            res.stdout,
        )
        self.assertIn("\\@dart_lang", res.stdout)
        self.assertIn('#callout(kind: "tip"', res.stdout)
        self.assertIn(
            '#code_card(title: "bin/cli.dart", lang: "dart", highlight_lines: (1, 4),',
            res.stdout,
        )
        self.assertIn("void main(List<String> args)", res.stdout)

    def test_epub_pipeline_transforms(self):
        """Ensure EPUB filter pipeline preserves native HTML/EPUB structures."""
        cmd = [
            "pandoc",
            "-f",
            "markdown",
            "-t",
            "html",
            "--lua-filter",
            str(self.epub_filter),
        ]
        input_md = (
            "## Intro {#doc-intro}\n\n"
            "* [characters](https://pub.dev/packages/characters)\n"
            "* [Language Tour](#doc-language)\n"
            "* [Doc](/overview)\n\n"
            "::: {.callout .callout-tip}\n**Tip** Use this!\n:::\n\n"
            '```{.dart title="bin/cli.dart" highlightLines="1,3"}\n'
            "import 'cli.dart';\n"
            "void main() {\n"
            "  print('Hi');\n"
            "}\n"
            "```\n"
        )
        res = subprocess.run(
            cmd, input=input_md, capture_output=True, text=True, check=False
        )
        self.assertEqual(res.returncode, 0, f"Pandoc failed: {res.stderr}")
        # External link preserved with text
        self.assertIn('href="https://pub.dev/packages/characters"', res.stdout)
        self.assertIn("characters</a>", res.stdout)
        # Internal anchor preserved with text
        self.assertIn('href="#doc-language"', res.stdout)
        self.assertIn("Language Tour</a>", res.stdout)
        # Relative link converted to absolute dart.dev URL
        self.assertIn('href="https://dart.dev/overview"', res.stdout)
        # Callout div preserved for epub.css styling
        self.assertIn("callout-tip", res.stdout)
        # Code container, title, badge, and line-highlight
        self.assertIn(
            '<div class="code-title">bin/cli.dart<span class="code-lang">dart</span></div>',
            res.stdout,
        )
        self.assertIn('<span class="code-lang">dart</span>', res.stdout)
        self.assertIn(
            "<span class=\"line-highlight\">import 'cli.dart';</span>", res.stdout
        )

    def test_main_filter_dispatcher(self):
        """Ensure main.lua dynamically delegates according to target format."""
        # Test Typst dispatch
        cmd_typst = [
            "pandoc",
            "-f",
            "markdown",
            "-t",
            "typst",
            "--lua-filter",
            str(self.main_filter),
        ]
        res_typst = subprocess.run(
            cmd_typst,
            input="* [Pkg](https://pub.dev/packages/characters)",
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(res_typst.returncode, 0)
        self.assertIn('#link("https://pub.dev/packages/characters")', res_typst.stdout)

        # Test HTML dispatch
        cmd_html = [
            "pandoc",
            "-f",
            "markdown",
            "-t",
            "html",
            "--lua-filter",
            str(self.main_filter),
        ]
        res_html = subprocess.run(
            cmd_html,
            input="* [Pkg](https://pub.dev/packages/characters)",
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(res_html.returncode, 0)
        self.assertIn('href="https://pub.dev/packages/characters"', res_html.stdout)


if __name__ == "__main__":
    unittest.main()
