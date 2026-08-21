-- typst_fix.lua
-- Backwards compatibility wrapper forwarding to main.lua

local script_path = debug.getinfo(1, "S").source:sub(2)
local script_dir = script_path:match("(.*/)") or "./"

return dofile(script_dir .. "main.lua")
