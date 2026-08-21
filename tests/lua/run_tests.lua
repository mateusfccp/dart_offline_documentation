-- run_tests.lua
-- Master test runner for Pandoc Lua filter pipelines and transforms

local script_path = debug.getinfo(1, "S").source:sub(2)
local script_dir = script_path:match("(.*/)") or "./"
local root_dir = script_dir .. "../../"

package.path = script_dir .. "?.lua;" .. root_dir .. "src/filters/?.lua;" .. root_dir .. "src/filters/transforms/?.lua;" .. root_dir .. "src/filters/transforms/typst/?.lua;" .. root_dir .. "src/filters/transforms/epub/?.lua;" .. root_dir .. "src/filters/transforms/common/?.lua;" .. package.path

local passed = 0
local failed = 0

local function assert_equal(actual, expected, message)
  if actual == expected then
    passed = passed + 1
  else
    failed = failed + 1
    print("  [FAIL] " .. (message or "") .. "\n    Expected: " .. tostring(expected) .. "\n    Got:      " .. tostring(actual))
  end
end

local function assert_contains(haystack, needle, message)
  if haystack and string.find(haystack, needle, 1, true) then
    passed = passed + 1
  else
    failed = failed + 1
    print("  [FAIL] " .. (message or "") .. "\n    Expected substring: " .. tostring(needle) .. "\n    Got: " .. tostring(haystack))
  end
end

print("=== Running Modular Filter AST Tests ===")

local test_typst = require("test_typst_pipeline")
test_typst.run(assert_equal, assert_contains)

local test_epub = require("test_epub_pipeline")
test_epub.run(assert_equal, assert_contains)

print(string.format("\n=========================================="))
print(string.format("All Lua Tests Completed: %d passed, %d failed", passed, failed))
print(string.format("=========================================="))

if failed > 0 then
  os.exit(1)
end
