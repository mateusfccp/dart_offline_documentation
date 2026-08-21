-- cleanups.lua
-- EPUB AST transform for removing unsupported or malformed raw HTML artifacts

local M = {}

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
