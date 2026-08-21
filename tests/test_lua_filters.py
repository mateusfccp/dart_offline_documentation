"""
Python unittest wrapper for Lua unit test suite.
"""

import subprocess
import unittest
from pathlib import Path


class TestLuaFilters(unittest.TestCase):
    def test_run_lua_unit_tests(self):
        repo_root = Path(__file__).parent.parent
        lua_test_runner = repo_root / "tests" / "lua" / "run_tests.lua"

        self.assertTrue(
            lua_test_runner.exists(), "tests/lua/run_tests.lua should exist"
        )

        res = subprocess.run(
            ["pandoc", "lua", str(lua_test_runner)],
            cwd=repo_root,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(
            res.returncode, 0, f"Lua unit tests failed:\n{res.stdout}\n{res.stderr}"
        )
        self.assertIn("0 failed", res.stdout)


if __name__ == "__main__":
    unittest.main()
