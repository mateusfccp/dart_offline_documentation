-- code_highlight.lua
-- Typst AST transform for code block syntax highlighting, titles, language badges, and bounded excerpt highlights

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
        table.insert(lines, i)
      end
    else
      local num = tonumber(part:match("^(%d+)$"))
      if num then
        table.insert(lines, num)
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

  if title or #highlight_lines > 0 or has_word_hl then
    local clean_code = elem.text
    local show_rules = {}

    if has_word_hl then
      local targets = {}
      local seen = {}
      for target in elem.text:gmatch("%[!(.-)!%]") do
        if #target > 0 and not seen[target] then
          seen[target] = true
          table.insert(targets, target)
        end
      end

      clean_code = elem.text:gsub("%[!(.-)!%]", "%1")

      for _, target in ipairs(targets) do
        if target:match("^[%a_][%w_]*$") then
          local escaped = target:gsub("([%^%$%(%)%%%.%[%]%*%+%-%?%{%}])", "\\%1")
          table.insert(show_rules, '#show regex("\\\\b' .. escaped .. '\\\\b"): w => highlight(fill: rgb("#fff3cd"), top-edge: "ascender", bottom-edge: "descender", extent: 0pt)[#w]')
        else
          local escaped = target:gsub("\\", "\\\\"):gsub('"', '\\"')
          table.insert(show_rules, '#show "' .. escaped .. '": w => highlight(fill: rgb("#fff3cd"), top-edge: "ascender", bottom-edge: "descender", extent: 0pt)[#w]')
        end
      end
    end

    local title_arg = title and ('title: "' .. title:gsub('\\', '\\\\'):gsub('"', '\\"') .. '"') or 'title: none'
    local lang_arg = 'lang: "' .. lang .. '"'
    local hl_arg = "highlight_lines: ()"
    if #highlight_lines > 0 then
      if #highlight_lines == 1 then
        hl_arg = "highlight_lines: (" .. tostring(highlight_lines[1]) .. ",)"
      else
        hl_arg = "highlight_lines: (" .. table.concat(highlight_lines, ", ") .. ")"
      end
    end

    local rules_prefix = #show_rules > 0 and (table.concat(show_rules, "\n  ") .. "\n  ") or ""
    local escaped_code = clean_code:gsub('\\', '\\\\'):gsub('"', '\\"'):gsub('\n', '\\n')
    local typst_raw
    if #show_rules > 0 then
      typst_raw = '[\n  ' .. rules_prefix .. '#code_card(' .. title_arg .. ', ' .. lang_arg .. ', ' .. hl_arg .. ', "' .. escaped_code .. '")\n]'
    else
      typst_raw = '#code_card(' .. title_arg .. ', ' .. lang_arg .. ', ' .. hl_arg .. ', "' .. escaped_code .. '")'
    end
    return pandoc.RawBlock("typst", typst_raw)
  end

  return elem
end

return M
