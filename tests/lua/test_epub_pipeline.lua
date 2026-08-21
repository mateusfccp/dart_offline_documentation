-- test_epub_pipeline.lua
-- Isolated unit tests for EPUB transforms and pipeline

local M = {}

function M.run(assert_equal, assert_contains)
  print("\n--- Running EPUB Pipeline Tests ---")
  FORMAT = "epub"

  local epub_links = require("transforms.epub.links")
  local epub_code = require("transforms.epub.code_highlight")
  local epub_cleanups = require("transforms.epub.cleanups")

  -- 1. Test EPUB external link preservation (native Pandoc Link, absolute URL)
  local link_ext = pandoc.Link(pandoc.Str("characters"), "https://pub.dev/packages/characters")
  local link_ext_res = epub_links.process_link(link_ext)
  assert_equal(link_ext_res.t, "Link", "EPUB external link returns native Link")
  assert_equal(pandoc.utils.stringify(link_ext_res.content), "characters", "EPUB preserves link text")
  assert_equal(link_ext_res.target, "https://pub.dev/packages/characters", "EPUB preserves target URL")

  -- 2. Test EPUB relative route resolution to absolute https://dart.dev/
  local link_rel = pandoc.Link(pandoc.Str("Language Tour"), "/language")
  local link_rel_res = epub_links.process_link(link_rel)
  assert_equal(link_rel_res.t, "Link", "EPUB relative link returns native Link")
  assert_equal(link_rel_res.target, "https://dart.dev/language", "EPUB converts relative link to absolute dart.dev URL")

  -- 3. Test EPUB internal anchor preservation (#doc-overview)
  local link_anchor = pandoc.Link(pandoc.Str("Overview"), "#doc-overview")
  local link_anchor_res = epub_links.process_link(link_anchor)
  assert_equal(link_anchor_res.t, "Link", "EPUB internal anchor returns native Link")
  assert_equal(link_anchor_res.target, "#doc-overview", "EPUB preserves internal anchor target")

  -- 4. Test EPUB code block highlight mark conversion
  local code_sample = {
    classes = { "dart" },
    text = "void main() { [!print('Hello');!] }"
  }
  local code_res = epub_code.process_code_block(code_sample)
  assert_equal(code_res.t, "RawBlock", "EPUB highlighted CodeBlock returns HTML RawBlock")
  assert_contains(code_res.text, '<mark class="code-highlight">print(\'Hello\');</mark>', "EPUB code emits mark tag")

  -- 4b. Test EPUB code block with title and line highlights
  local code_with_title = {
    classes = { "dart" },
    attributes = { title = "bin/cli.dart", highlightLines = "1,3" },
    text = "import 'package:cli/cli.dart';\nvoid main() {\n  print('Hi');\n}"
  }
  local epub_card_res = epub_code.process_code_block(code_with_title)
  assert_equal(epub_card_res.t, "RawBlock", "EPUB code block with title returns HTML RawBlock")
  assert_contains(epub_card_res.text, '<div class="code-title">bin/cli.dart<span class="code-lang">dart</span></div>', "EPUB code emits code-title div")
  assert_contains(epub_card_res.text, '<span class="line-highlight">import \'package:cli/cli.dart\';</span>', "EPUB code emits line-highlight span")
  assert_contains(epub_card_res.text, '<span class="code-lang">dart</span>', "EPUB code emits code-lang badge")

  -- 5. Test EPUB code block without highlight markers
  local plain_code = {
    classes = { "dartpad" },
    text = "int a = 1;"
  }
  local plain_res = epub_code.process_code_block(plain_code)
  assert_equal(plain_res.classes[1], "dart", "EPUB maps dartpad class to dart")
  assert_equal(plain_res.text, "int a = 1;", "EPUB preserves plain code text")

  -- 6. Test EPUB raw HTML cleanup
  local raw_aside = pandoc.RawBlock("html", "<aside>sidebar</aside>")
  local aside_res = epub_cleanups.process_raw_block(raw_aside)
  assert_equal(#aside_res, 0, "EPUB cleans raw <aside> blocks")

  local raw_a = pandoc.RawInline("html", '<a id="old-anchor"></a>')
  local a_res = epub_cleanups.process_raw_inline(raw_a)
  assert_equal(a_res.text, "", "EPUB strips raw anchor tags")
end

return M
