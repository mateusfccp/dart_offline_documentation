-- links.lua
-- Typst AST transform for link formatting and label resolution

local M = {}

function M.process_link(l, seen_ids)
  local target = l.target
  local text = pandoc.utils.stringify(l.content)
  if not text or text == "" or text:match("^%s*$") then
    text = target
  end

  -- Escape Typst markup special characters in text
  text = text:gsub("\\", "\\\\")
  text = text:gsub("%$", "\\$")
  text = text:gsub("<", "\\<"):gsub(">", "\\>")
  text = text:gsub("@", "\\@")
  text = text:gsub("%[", "\\["):gsub("%]", "\\]")
  text = text:gsub("_", "\\_")
  text = text:gsub("%*", "\\*")
  text = text:gsub("#", "\\#")
  text = text:gsub("`", "\\`")
  text = text:gsub("~", "\\~")
  text = text:gsub("//", "\\/\\/")
  text = text:gsub("/%*", "\\/\\*")

  -- Internal label anchor link (e.g. #doc-language-variables)
  if target:sub(1, 1) == "#" then
    local label = target:sub(2):gsub("[^%w%-%_]", "")
    if label ~= "" and (not seen_ids or seen_ids[label] or label:sub(1, 4) == "doc-") then
      return pandoc.RawInline("typst", '#link(<' .. label .. '>)' .. '[' .. text .. ' ]')
    else
      return pandoc.RawInline("typst", '#link("https://dart.dev/#' .. label .. '")[' .. text .. ' ]')
    end
  end

  -- Ensure external target is an absolute http/https URL
  if not (target:sub(1, 7) == "http://" or target:sub(1, 8) == "https://") then
    if target:sub(1, 1) == "/" then
      target = "https://dart.dev" .. target
    else
      target = "https://dart.dev/"
    end
  end

  -- Strip any remaining #fragment from external URLs for Typst compatibility
  if target:find("#") then
    local base = target:match("^(.-)#")
    target = (base and base ~= "") and base or "https://dart.dev/"
  end

  return pandoc.RawInline("typst", '#link("' .. target .. '")[' .. text .. ' ]')
end

function M.process_doc_links(doc, seen_ids)
  return doc:walk({
    Link = function(l)
      return M.process_link(l, seen_ids)
    end
  })
end

return M
