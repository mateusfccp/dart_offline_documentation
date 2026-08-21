-- links.lua
-- EPUB AST transform for native Link preservation and URL target normalization

local M = {}

function M.process_link(l)
  local target = l.target
  if not target or target == "" then
    return l
  end

  -- Keep internal document anchors intact for EPUB XHTML chapter cross-linking
  if target:sub(1, 1) == "#" then
    l.target = target
    return l
  end

  -- Ensure external URLs have absolute schemes
  if not (target:sub(1, 7) == "http://" or target:sub(1, 8) == "https://" or target:sub(1, 7) == "mailto:") then
    if target:sub(1, 1) == "/" then
      l.target = "https://dart.dev" .. target
    else
      l.target = "https://dart.dev/"
    end
  else
    l.target = target
  end

  return l
end

function M.process_doc_links(doc)
  return doc:walk({
    Link = function(l)
      return M.process_link(l)
    end
  })
end

return M
