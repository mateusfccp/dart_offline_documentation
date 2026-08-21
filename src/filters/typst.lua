-- typst.lua
-- Dedicated Pandoc filter pipeline for Typst (PDF) output

local script_path = debug.getinfo(1, "S").source:sub(2)
local script_dir = script_path:match("(.*/)") or "./"
package.path = script_dir .. "?.lua;" .. script_dir .. "transforms/?.lua;" .. script_dir .. "transforms/typst/?.lua;" .. script_dir .. "transforms/common/?.lua;" .. package.path

local header_ids = require("transforms.common.header_ids")
local typst_callouts = require("transforms.typst.callouts")
local typst_code_highlight = require("transforms.typst.code_highlight")
local typst_escapes = require("transforms.typst.escapes")
local typst_links = require("transforms.typst.links")
local typst_tables = require("transforms.typst.tables")

local seen_doc_ids = {}

return {
  {
    Header = function(elem)
      return elem
    end,
    Span = function(elem)
      return typst_escapes.process_span(elem)
    end,
    Str = function(elem)
      return typst_escapes.process_str(elem)
    end,
    Note = function(elem)
      return typst_escapes.process_note(elem)
    end,
    Strong = function(elem)
      return typst_escapes.process_strong(elem)
    end,
    RawInline = function(elem)
      return typst_escapes.process_raw_inline(elem)
    end,
    RawBlock = function(elem)
      return typst_escapes.process_raw_block(elem)
    end,
    Div = function(elem)
      return typst_callouts.process_div(elem)
    end,
    CodeBlock = function(elem)
      return typst_code_highlight.process_code_block(elem)
    end,
    Cite = function(elem)
      return typst_escapes.process_cite(elem)
    end,
    Table = function(elem)
      return typst_tables.process_table(elem)
    end,
  },
  {
    Pandoc = function(doc)
      local deduped_doc, seen_ids = header_ids.collect_and_dedup_headers(doc)
      seen_doc_ids = seen_ids
      return typst_links.process_doc_links(deduped_doc, seen_doc_ids)
    end,
  },
}
