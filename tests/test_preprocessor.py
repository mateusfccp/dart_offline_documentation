"""
Unit tests for builder/preprocessor.py.
"""

import unittest

from src.builder.preprocessor import (
    clean_code_fences,
    convert_callout_containers,
    convert_web_components,
    expand_channel_loops,
    extract_frontmatter,
    replace_liquid_tags,
)


class TestPreprocessor(unittest.TestCase):
    def test_extract_frontmatter(self):
        content = "---\ntitle: 'Dart Tour'\ncategory: 'docs'\n---\n# Hello World"
        body, fm = extract_frontmatter(content)
        self.assertEqual(fm.get("title"), "Dart Tour")
        self.assertEqual(fm.get("category"), "docs")
        self.assertEqual(body.strip(), "# Hello World")

    def test_expand_channel_loops(self):
        content = (
            "{% for channel in page.channelList %}Channel: {{channel}}{% endfor %}"
        )
        expanded = expand_channel_loops(content)
        self.assertIn("Channel: Stable", expanded)
        self.assertIn("Channel: Beta", expanded)
        self.assertIn("Channel: Dev", expanded)

    def test_replace_liquid_tags(self):
        fm = {"title": "My Page"}
        content = "API: {{ site.dart-api }}, Title: {{ page.title }}, Status: {{ experimental }}"
        replaced = replace_liquid_tags(content, fm)
        self.assertEqual(
            replaced,
            "API: https://api.dart.dev, Title: My Page, Status: **[Experimental]**",
        )

    def test_clean_code_fences(self):
        content = "```dartpad\n\nvoid main() {\n  [!runZonedGuarded!](() {});\n}\n```"
        cleaned = clean_code_fences(content)
        self.assertIn("```dart\nvoid main() {", cleaned)

        # Test attribute normalization and list indentation preservation
        list_code = "1. Step one:\n\n    ```dart title=\"bin/cli.dart\" highlightLines=1,4\n    import 'cli.dart';\n    ```\n"
        cleaned_list = clean_code_fences(list_code)
        self.assertIn(
            '    ```{.dart title="bin/cli.dart" highlightLines="1,4"}', cleaned_list
        )

    def test_convert_callout_containers(self):
        content = ":::note Custom Title\nThis is a note.\n:::"
        converted = convert_callout_containers(content)
        self.assertIn(".callout .callout-note", converted)
        self.assertIn("**Custom Title**", converted)

        sentence_content = ":::note Main channel builds are unsigned.\n:::"
        converted_sentence = convert_callout_containers(sentence_content)
        self.assertIn("**Note**", converted_sentence)
        self.assertIn("Main channel builds are unsigned.", converted_sentence)

    def test_convert_web_components(self):
        content = '<DashImage src="sample.png" alt="Sample" caption="A caption" />'
        converted = convert_web_components(content)
        self.assertIn("![Sample](sample.png)", converted)
        self.assertIn("*A caption*", converted)

        card_content = '<Card title="Get Started" link="/get-dart" />'
        converted_card = convert_web_components(card_content)
        self.assertIn("- **[Get Started](/get-dart)**", converted_card)

    def test_convert_html_anchors(self):
        from src.builder.preprocessor import convert_html_anchors

        content = (
            '<a href="/learn/tutorial" class="outlined-button-cta">Start learning</a>'
        )
        converted = convert_html_anchors(content)
        self.assertIn("[Start learning](/learn/tutorial)", converted)

    def test_convert_html_images(self):
        from src.builder.preprocessor import convert_html_images

        content = '<img class="light-mode-visible" src="/assets/img/logo.png" alt="Logo"><img class="dark-mode-visible" src="/assets/img/logo-dark.png" alt="Logo">'
        converted = convert_html_images(content)
        self.assertIn("![Logo](/assets/img/logo.png)", converted)
        self.assertNotIn("logo-dark.png", converted)

    def test_adjust_image_paths(self):
        import tempfile
        from pathlib import Path

        from src.builder.preprocessor import adjust_image_paths

        repo_root = Path(__file__).parent.parent.resolve()
        output_assets_dir = repo_root / "output" / "assets"
        test_asset_names = ["test_logo_isolated.png", "test_local_diagram.png"]

        try:
            with tempfile.TemporaryDirectory() as tmpdir:
                fake_site_www = Path(tmpdir) / "site-www"
                content_root = fake_site_www / "src" / "content"
                doc_dir = content_root / "language"
                doc_dir.mkdir(parents=True)
                file_path = doc_dir / "tour.md"

                assets_img_dir = fake_site_www / "site" / "web" / "assets" / "img"
                assets_img_dir.mkdir(parents=True)
                (assets_img_dir / "test_logo_isolated.png").write_bytes(b"PNGDATA")
                (doc_dir / "test_local_diagram.png").write_bytes(b"PNGDATA")

                content = (
                    "![Logo](/assets/img/test_logo_isolated.png) "
                    "![Diagram](test_local_diagram.png) "
                    "![Remote](https://example.com/logo.png) "
                    "![Missing](/assets/img/nonexistent_asset.png)"
                )
                adjusted = adjust_image_paths(content, file_path, content_root)
                self.assertIn(
                    "![Logo](output/assets/test_logo_isolated.png)", adjusted
                )
                self.assertIn(
                    "![Diagram](output/assets/test_local_diagram.png)", adjusted
                )
                self.assertIn("*Remote*", adjusted)
                self.assertIn("*Missing*", adjusted)
        finally:
            for name in test_asset_names:
                copied = output_assets_dir / name
                if copied.exists():
                    copied.unlink()


if __name__ == "__main__":
    unittest.main()
