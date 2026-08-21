-- main.lua
-- Unified format dispatcher routing to the appropriate backend filter pipeline

local script_path = debug.getinfo(1, "S").source:sub(2)
local script_dir = script_path:match("(.*/)") or "./"

if FORMAT == "typst" then
  return dofile(script_dir .. "typst.lua")
else
  return dofile(script_dir .. "epub.lua")
end
