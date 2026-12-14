-- escapes.lua
-- Typst AST transform for character escaping (@ handles, cites, notes, spans)

local M = {}

local function escape_typst_raw_inline(txt)
  txt = txt:gsub("\\", "\\\\")
  txt = txt:gsub("%$", "\\$")
  txt = txt:gsub("<", "\\<"):gsub(">", "\\>")
  txt = txt:gsub("@", "\\@")
  txt = txt:gsub("%[", "\\["):gsub("%]", "\\]")
  txt = txt:gsub("%*", "\\*")
  txt = txt:gsub("#", "\\#")
  txt = txt:gsub("`", "\\`")
  txt = txt:gsub("~", "\\~")
  txt = txt:gsub("//", "\\/\\/")
  txt = txt:gsub("/%*", "\\/\\*")
  return txt
end

function M.process_str(s)
  if s.text and s.text:find("@") then
    return pandoc.RawInline("typst", escape_typst_raw_inline(s.text))
  end
  return s
end

function M.process_cite(c)
  local text = pandoc.utils.stringify(c.content)
  if not text or text == "" then
    local parts = {}
    for _, cit in ipairs(c.citations or {}) do
      table.insert(parts, "@" .. cit.id)
    end
    text = table.concat(parts, ", ")
  end
  if not text or text == "" then
    text = pandoc.utils.stringify(c)
  end
  return pandoc.RawInline("typst", escape_typst_raw_inline(text))
end

function M.process_note(n)
  local text = pandoc.utils.stringify(n)
  return pandoc.Str(" (" .. text .. ")")
end

function M.process_span(span)
  for _, cls in ipairs(span.classes) do
    if cls:match("^%d+%.%d+") then
      span.classes = {}
      span.attributes = {}
      return span
    end
  end
  return span
end

function M.process_strong(st)
  for _, inline in ipairs(st.content) do
    if inline.t == "Link" or inline.t == "RawInline" then
      return st.content
    end
  end
  return st
end

function M.process_raw_inline(raw)
  if raw.format == "html" then
    local txt = raw.text:lower()
    if txt:find("<a") or txt:find("</a>") or txt:find("href=") or txt:find("id=") or txt:find("<aside") or txt:find("</aside>") then
      return pandoc.Str("")
    end
  end
  return raw
end

function M.process_raw_block(raw)
  if raw.format == "html" then
    local txt = raw.text:lower()
    if txt:find("<a") or txt:find("</a>") or txt:find("href=") or txt:find("id=") or txt:find("<aside") or txt:find("</aside>") then
      return {}
    end
  end
  return raw
end

return M
