"""
Unit tests for builder/links.py.
"""

import unittest

from src.builder.links import resolve_link_target, rewrite_links


class TestLinks(unittest.TestCase):
    def test_resolve_link_target(self):
        compiled_routes = {
            "/language/variables": "doc-language-variables",
            "/get-dart": "doc-get-dart",
        }
        compiled_modules = {"language", "get-dart"}

        # Case 1: Compiled internal route resolves to internal anchor for relative in-book navigation
        self.assertEqual(
            resolve_link_target(
                "/language/variables", compiled_routes, compiled_modules
            ),
            "#doc-language-variables",
        )
        self.assertEqual(
            resolve_link_target(
                "https://dart.dev/language/variables", compiled_routes, compiled_modules
            ),
            "#doc-language-variables",
        )

        # Case 2: Uncompiled internal route
        self.assertEqual(
            resolve_link_target(
                "/blog/release-notes", compiled_routes, compiled_modules
            ),
            "https://dart.dev/blog/release-notes",
        )

        # Case 3: External non-dart URL
        self.assertEqual(
            resolve_link_target(
                "https://github.com/dart-lang/sdk", compiled_routes, compiled_modules
            ),
            "https://github.com/dart-lang/sdk",
        )

        # Case 4: Same-page fragment
        self.assertEqual(
            resolve_link_target("#install", compiled_routes, compiled_modules),
            "#install",
        )

        # Case 5: Local file paths and image extensions
        self.assertEqual(
            resolve_link_target(
                "/Users/mateusfccp/logo.png", compiled_routes, compiled_modules
            ),
            "/Users/mateusfccp/logo.png",
        )
        self.assertEqual(
            resolve_link_target(
                ".cache/src_assets/img/logo.svg", compiled_routes, compiled_modules
            ),
            ".cache/src_assets/img/logo.svg",
        )

    def test_rewrite_links(self):
        compiled_routes = {"/language/variables": "doc-language-variables"}
        compiled_modules = {"language"}

        content = "Check [Variables](/language/variables) and [Blog](/blog) and [SDK](https://github.com/dart-lang/sdk)."
        rewritten = rewrite_links(content, compiled_routes, compiled_modules)
        self.assertIn("[Variables](#doc-language-variables)", rewritten)
        self.assertIn("[Blog](https://dart.dev/blog)", rewritten)
        self.assertIn("[SDK](https://github.com/dart-lang/sdk)", rewritten)

        # Reference link
        ref_content = "[var-link]: /language/variables"
        ref_rewritten = rewrite_links(ref_content, compiled_routes, compiled_modules)
        self.assertEqual(ref_rewritten, "[var-link]: #doc-language-variables")


if __name__ == "__main__":
    unittest.main()
