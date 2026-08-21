"""
Unit tests for builder/routes.py.
"""

import unittest
from pathlib import Path

from src.builder.routes import (
    build_route_maps,
    get_file_route,
    route_to_anchor_id,
)


class TestRoutes(unittest.TestCase):
    def setUp(self):
        self.content_root = Path("/mock/src/content")

    def test_get_file_route(self):
        self.assertEqual(
            get_file_route(
                self.content_root / "language/variables.md", self.content_root
            ),
            "/language/variables",
        )
        self.assertEqual(
            get_file_route(self.content_root / "get-dart/index.md", self.content_root),
            "/get-dart",
        )
        self.assertEqual(
            get_file_route(self.content_root / "index.md", self.content_root), "/index"
        )
        self.assertEqual(
            get_file_route(self.content_root / "docs.html", self.content_root), "/docs"
        )

    def test_route_to_anchor_id(self):
        self.assertEqual(
            route_to_anchor_id("/language/variables"), "doc-language-variables"
        )
        self.assertEqual(route_to_anchor_id("/get-dart"), "doc-get-dart")
        self.assertEqual(route_to_anchor_id("/index"), "doc-index")
        self.assertEqual(
            route_to_anchor_id("/get_dart/sub_page"), "doc-get-dart-sub-page"
        )

    def test_build_route_maps(self):
        files = [
            self.content_root / "language/variables.md",
            self.content_root / "get-dart/index.md",
        ]
        compiled_routes, compiled_modules = build_route_maps(files, self.content_root)
        self.assertIn("/language/variables", compiled_routes)
        self.assertIn("/get-dart", compiled_routes)
        self.assertEqual(
            compiled_routes["/language/variables"], "doc-language-variables"
        )
        self.assertIn("language", compiled_modules)
        self.assertIn("get-dart", compiled_modules)


if __name__ == "__main__":
    unittest.main()
