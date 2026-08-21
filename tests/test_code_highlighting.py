import subprocess
import unittest
from pathlib import Path


class TestCodeHighlighting(unittest.TestCase):
    def setUp(self):
        self.repo_root = Path(__file__).parent.parent

    def test_template_typ_has_clean_raw_styling_rules(self):
        template_path = self.repo_root / "src" / "template.typ"
        self.assertTrue(template_path.exists(), "src/template.typ should exist")
        content = template_path.read_text(encoding="utf-8")

        self.assertIn(
            "show raw.where(block: true):",
            content,
            "template.typ should style block raw code",
        )
        self.assertIn(
            "show raw.where(block: false):",
            content,
            "template.typ should style inline raw code",
        )

    def test_epub_css_has_code_highlight_styles(self):
        epub_css_path = self.repo_root / "src" / "epub.css"
        self.assertTrue(epub_css_path.exists(), "src/epub.css should exist")
        content = epub_css_path.read_text(encoding="utf-8")

        self.assertIn(
            "mark.code-highlight",
            content,
            "epub.css should contain mark.code-highlight rule",
        )
        self.assertIn(
            "#fff3cd",
            content,
            "epub.css mark.code-highlight should have soft yellow background (#fff3cd)",
        )

    def test_typst_fix_lua_html_formatting(self):
        lua_filter = self.repo_root / "src" / "filters" / "typst_fix.lua"
        self.assertTrue(lua_filter.exists(), "src/filters/typst_fix.lua should exist")

        cmd = [
            "pandoc",
            "-f",
            "markdown",
            "-t",
            "html",
            "--lua-filter",
            str(lua_filter),
        ]
        input_md = (
            "```dart\nclass PilotedCraft extends Spacecraft [!with!] Piloted {}\n```"
        )
        res = subprocess.run(
            cmd, input=input_md, capture_output=True, text=True, check=False
        )
        self.assertEqual(res.returncode, 0, f"Pandoc failed: {res.stderr}")
        self.assertIn('<mark class="code-highlight">with</mark>', res.stdout)

    def test_typst_fix_lua_typst_formatting(self):
        lua_filter = self.repo_root / "src" / "filters" / "typst_fix.lua"
        self.assertTrue(lua_filter.exists(), "src/filters/typst_fix.lua should exist")

        cmd = [
            "pandoc",
            "-f",
            "markdown",
            "-t",
            "typst",
            "--lua-filter",
            str(lua_filter),
        ]
        input_md = (
            "```dart\nclass PilotedCraft extends Spacecraft [!with!] Piloted {}\n```"
        )
        res = subprocess.run(
            cmd, input=input_md, capture_output=True, text=True, check=False
        )
        self.assertEqual(res.returncode, 0, f"Pandoc failed: {res.stderr}")
        self.assertIn("#code_card(", res.stdout)
        self.assertIn(
            'show regex("\\\\bwith\\\\b"): w => highlight(fill: rgb("#fff3cd"), top-edge: "ascender", bottom-edge: "descender", extent: 0pt)[#w]',
            res.stdout,
        )
        self.assertIn(
            "class PilotedCraft extends Spacecraft with Piloted {}", res.stdout
        )
        self.assertNotIn("[!with!]", res.stdout)

    def test_typst_fix_lua_epub_formatting(self):
        project_root = Path(__file__).resolve().parent.parent
        lua_filter = project_root / "src" / "filters" / "typst_fix.lua"
        cmd = [
            "pandoc",
            "-f",
            "markdown",
            "-t",
            "html",
            "--lua-filter",
            str(lua_filter),
        ]
        input_md = "* [characters](https://pub.dev/packages/characters)\n* [Language](#doc-language)\n"
        res = subprocess.run(
            cmd, input=input_md, capture_output=True, text=True, check=False
        )
        self.assertEqual(res.returncode, 0, f"Pandoc failed: {res.stderr}")
        # Ensure native links are preserved with text intact in EPUB
        # pandoc epub contains characters link text
        self.assertIn("characters", res.stdout)
        self.assertIn("https://pub.dev/packages/characters", res.stdout)


if __name__ == "__main__":
    unittest.main()
