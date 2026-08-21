-- header_ids.lua
-- Common AST transform for tracking and deduplicating header IDs

local M = {}

function M.collect_and_dedup_headers(doc)
  local seen_ids = {}
  local id_counts = {}

  doc = doc:walk({
    Header = function(h)
      if h.identifier and h.identifier ~= "" then
        if not seen_ids[h.identifier] then
          seen_ids[h.identifier] = true
          id_counts[h.identifier] = 1
        else
          local count = (id_counts[h.identifier] or 1) + 1
          id_counts[h.identifier] = count
          h.identifier = h.identifier .. "-" .. tostring(count)
          seen_ids[h.identifier] = true
        end
      end
      return h
    end,
  })

  return doc, seen_ids
end

return M
