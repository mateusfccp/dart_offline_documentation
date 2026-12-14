-- test_typst_pipeline.lua
-- Isolated unit tests for Typst transforms and pipeline

local M = {}

function M.run(assert_equal, assert_contains)
  print("\n--- Running Typst Pipeline Tests ---")
  FORMAT = "typst"

  local typst_links = require("transforms.typst.links")
  local typst_callouts = require("transforms.typst.callouts")
  local typst_code = require("transforms.typst.code_highlight")
  local typst_tables = require("transforms.typst.tables")
  local typst_escapes = require("transforms.typst.escapes")
  local header_ids = require("transforms.common.header_ids")

  -- 1. Test Typst code highlight with bounding box
  local code_sample = {
    classes = { "dart" },
    text = "class PilotedCraft extends Spacecraft [!with!] Piloted {}"
  }
  local code_res = typst_code.process_code_block(code_sample)
  assert_equal(code_res.t, "RawBlock", "Typst CodeBlock returns RawBlock")
  assert_contains(code_res.text, 'top-edge: "ascender"', "Typst CodeBlock sets top-edge ascender")
  assert_contains(code_res.text, 'bottom-edge: "descender"', "Typst CodeBlock sets bottom-edge descender")
  assert_contains(code_res.text, "extent: 0pt", "Typst CodeBlock sets extent 0pt")
  assert_contains(code_res.text, "class PilotedCraft extends Spacecraft with Piloted {}", "Typst CodeBlock strips highlight tags")

  -- 1b. Test Typst code block with title and highlightLines
  local code_with_title_lines = {
    classes = { "dart" },
    attributes = { title = "bin/cli.dart", highlightLines = "1,4" },
    text = "import 'package:cli/cli.dart';\nvoid main() {\n  print('Hi');\n}"
  }
  local card_res = typst_code.process_code_block(code_with_title_lines)
  assert_equal(card_res.t, "RawBlock", "Typst code_card returns RawBlock")
  assert_contains(card_res.text, '#code_card(title: "bin/cli.dart", lang: "dart", highlight_lines: (1, 4),', "Typst code_card emits title and line highlights")

  -- 2. Test Typst Callout block conversion
  local div_callout = {
    classes = { "callout-warning" },
    content = {
      { t = "Para", content = { pandoc.Strong({ pandoc.Str("Warning:") }), pandoc.Str(" Be careful") } }
    }
  }
  local callout_res = typst_callouts.process_div(div_callout)
  assert_equal(type(callout_res), "table", "Typst callout returns table of blocks")
  assert_contains(callout_res[1].text, '#callout(kind: "warning", title: "Warning")', "Typst callout emits #callout block")

  -- 3. Test Typst Callout header unwrapping
  local div_header = {
    classes = { "note" },
    content = { pandoc.Header(3, pandoc.Str("Important Title")) }
  }
  local unwrapped = typst_callouts.process_div(div_header)
  assert_equal(#unwrapped, 1, "Div containing Header unwraps")
  assert_equal(unwrapped[1].t, "Header", "Unwrapped item is Header")

  -- 4. Test Typst link escaping (///, @, _)
  local link_comment = pandoc.Link(pandoc.Str("DO use /// doc comments"), "https://dart.dev/effective-dart")
  local link_res = typst_links.process_link(link_comment)
  assert_equal(link_res.t, "RawInline", "Typst link returns RawInline")
  assert_contains(link_res.text, "\\/\\//", "Typst link escapes // comment markers")

  local link_at = pandoc.Link(pandoc.Str("Follow @dart_lang"), "https://twitter.com/dart_lang")
  local link_at_res = typst_links.process_link(link_at)
  assert_contains(link_at_res.text, "\\@dart\\_lang", "Typst link escapes @ handle")

  local link_special = pandoc.Link(
    { pandoc.Code("$DART_DATA_HOME/install/bin"), pandoc.Space(), pandoc.Str("directory <path>") },
    "#add-installed-tools-to-your-path"
  )
  local link_special_res = typst_links.process_link(link_special)
  assert_contains(
    link_special_res.text,
    "#link(<add-installed-tools-to-your-path>)[\\$DART\\_DATA\\_HOME/install/bin directory \\<path\\> ]",
    "Typst link escapes $, _, <, and >"
  )

  -- 5. Test Typst internal label links
  local link_internal = pandoc.Link(pandoc.Str("Variables"), "#doc-language-variables")
  local link_int_res = typst_links.process_link(link_internal)
  assert_contains(link_int_res.text, "#link(<doc-language-variables>)[Variables ]", "Typst link generates <label> reference")

  -- 6. Test Typst escapes for plain strings (@ and special chars)
  local str_elem = pandoc.Str("info@dart.dev")
  local str_res = typst_escapes.process_str(str_elem)
  assert_equal(str_res.t, "RawInline", "Typst Str with @ returns RawInline")
  assert_contains(str_res.text, "info\\@dart.dev", "Typst Str escapes @")

  local str_special = pandoc.Str("$pkg@<ver>")
  local str_special_res = typst_escapes.process_str(str_special)
  assert_contains(str_special_res.text, "\\$pkg\\@\\<ver\\>", "Typst Str with @ escapes $, <, and >")

  -- 7. Test Typst tables colspec reset & cell walking
  local table_elem = {
    colspecs = { { "AlignLeft", 0.5 }, { "AlignRight", 0.5 } },
    head = {
      rows = {
        {
          cells = {
            { contents = { pandoc.Para({ pandoc.Link(pandoc.Str("Core"), "https://dart.dev/core") }) } }
          }
        }
      }
    }
  }
  local table_res = typst_tables.process_table(table_elem)
  assert_equal(table_res.colspecs[1][2], nil, "Typst table resets colspec width")
  local walked_cell = table_res.head.rows[1].cells[1].contents[1].content[1]
  assert_equal(walked_cell.t, "RawInline", "Typst table cell link transformed to RawInline")
  assert_contains(walked_cell.text, '#link("https://dart.dev/core")', "Typst table cell link has correct URL")

  -- 8. Test common Header ID deduplication
  local doc = pandoc.Pandoc({
    pandoc.Header(2, pandoc.Str("Heading"), pandoc.Attr("my-id")),
    pandoc.Header(2, pandoc.Str("Heading 2"), pandoc.Attr("my-id"))
  })
  local deduped_doc, seen = header_ids.collect_and_dedup_headers(doc)
  assert_equal(seen["my-id"], true, "Seen ID tracked")
  assert_equal(seen["my-id-2"], true, "Duplicate ID incremented to -2")
end

return M
