-- callouts.lua
-- Typst AST transform for converting callout Divs into #callout() Typst functions

local M = {}

function M.process_div(elem)
  -- Unwrap any Div containing Header elements to prevent nesting headings inside Typst #block[...]
  for _, block in ipairs(elem.content) do
    if block.t == "Header" then
      return elem.content
    end
  end

  local kind = nil
  for _, cls in ipairs(elem.classes) do
    if cls:sub(1, 8) == "callout-" then
      kind = cls:sub(9)
      break
    end
  end

  if kind then
    local kind_str = kind
    local title_str = nil

    if #elem.content > 0 and elem.content[1].t == "Para" then
      local para = elem.content[1]
      if #para.content > 0 and para.content[1].t == "Strong" then
        title_str = pandoc.utils.stringify(para.content[1])
        title_str = title_str:gsub(":%s*$", "")
        table.remove(para.content, 1)
        if #para.content == 0 then
          table.remove(elem.content, 1)
        end
      end
    end

    local title_attr = title_str and ('title: "' .. title_str .. '"') or 'title: none'
    local open_call = pandoc.RawBlock("typst", '#callout(kind: "' .. kind_str .. '", ' .. title_attr .. ')[\n')
    local close_call = pandoc.RawBlock("typst", "\n]\n")

    local new_content = { open_call }
    for _, block in ipairs(elem.content) do
      table.insert(new_content, block)
    end
    table.insert(new_content, close_call)

    return new_content
  end

  return elem
end

return M
