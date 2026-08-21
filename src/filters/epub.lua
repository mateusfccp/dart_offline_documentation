-- epub.lua
-- Dedicated Pandoc filter pipeline for EPUB / HTML output

local script_path = debug.getinfo(1, "S").source:sub(2)
local script_dir = script_path:match("(.*/)") or "./"
package.path = script_dir .. "?.lua;" .. script_dir .. "transforms/?.lua;" .. script_dir .. "transforms/epub/?.lua;" .. script_dir .. "transforms/common/?.lua;" .. package.path

local epub_cleanups = require("transforms.epub.cleanups")
local epub_code_highlight = require("transforms.epub.code_highlight")
local epub_links = require("transforms.epub.links")

return {
  {
    RawInline = function(elem)
      return epub_cleanups.process_raw_inline(elem)
    end,
    RawBlock = function(elem)
      return epub_cleanups.process_raw_block(elem)
    end,
    CodeBlock = function(elem)
      return epub_code_highlight.process_code_block(elem)
    end,
    Link = function(elem)
      return epub_links.process_link(elem)
    end,
  },
}
