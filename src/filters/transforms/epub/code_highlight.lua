-- code_highlight.lua
-- EPUB AST transform for code block formatting, titles, language badges, and mark/line highlighting

local M = {}

local function parse_highlight_lines(hl_str)
  if not hl_str or hl_str == "" then
    return {}
  end
  local lines = {}
  for part in hl_str:gmatch("[^,%s]+") do
    local s, e = part:match("^(%d+)%-(%d+)$")
    if s and e then
      for i = tonumber(s), tonumber(e) do
        lines[i] = true
      end
    else
      local num = tonumber(part:match("^(%d+)$"))
      if num then
        lines[num] = true
      end
    end
  end
  return lines
end

function M.process_code_block(elem)
  if #elem.classes == 0 then
    elem.classes = { "dart" }
  else
    for i, cls in ipairs(elem.classes) do
      if cls == "dartpad" or cls == "flutter" then
        elem.classes[i] = "dart"
      elseif cls == "yaml-mode" then
        elem.classes[i] = "yaml"
      elseif cls == "powershell" then
        elem.classes[i] = "ps"
      end
    end
  end

  local lang = elem.classes[1] or "dart"
  local title = elem.attributes and (elem.attributes.title or elem.attributes["title"])
  local hl_attr = elem.attributes and (elem.attributes.highlightLines or elem.attributes["highlightLines"] or elem.attributes.highlight or elem.attributes["highlight"])
  local highlight_lines = parse_highlight_lines(hl_attr)
  local has_word_hl = elem.text:find("%[!") ~= nil

  if title or next(highlight_lines) ~= nil or has_word_hl then
    local lines = {}
    local line_num = 1
    for line in (elem.text .. "\n"):gmatch("(.-)\r?\n") do
      if line_num <= #elem.text:gsub("[^\n]", "") + 1 then
        local line_escaped = line:gsub("&", "&amp;"):gsub("<", "&lt;"):gsub(">", "&gt;")
        if has_word_hl then
          line_escaped = line_escaped:gsub("%[!(.-)!%]", '<mark class="code-highlight">%1</mark>')
        end
        if highlight_lines[line_num] then
          table.insert(lines, '<span class="line-highlight">' .. line_escaped .. '</span>')
        else
          table.insert(lines, line_escaped)
        end
        line_num = line_num + 1
      end
    end

    local code_html = table.concat(lines, "\n")
    local lang_badge = '<span class="code-lang">' .. lang .. '</span>'
    local title_html = ""
    local pre_badge = ""
    if title then
      title_html = '<div class="code-title">' .. title:gsub("&", "&amp;"):gsub("<", "&lt;"):gsub(">", "&gt;") .. lang_badge .. '</div>'
    else
      pre_badge = lang_badge
    end
    local raw_html = '<div class="code-container">' .. title_html .. '<div class="sourceCode"><pre class="sourceCode ' .. lang .. '">' .. pre_badge .. '<code>' .. code_html .. '</code></pre></div></div>'
    return pandoc.RawBlock("html", raw_html)
  end

  return elem
end

return M
