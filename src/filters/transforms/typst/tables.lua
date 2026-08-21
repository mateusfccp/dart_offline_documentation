-- tables.lua
-- Typst AST transform for table column layout and cell link preservation

local links = require("transforms.typst.links")

local M = {}

function M.process_table(elem)
  if elem.colspecs then
    for i, colspec in ipairs(elem.colspecs) do
      elem.colspecs[i] = { colspec[1], nil }
    end
  end

  local function walk_cell(cell)
    local new_contents = {}
    for _, block in ipairs(cell.contents) do
      local walked = block:walk({
        Link = function(l)
          return links.process_link(l)
        end,
      })
      table.insert(new_contents, walked)
    end
    cell.contents = new_contents
    return cell
  end

  if elem.head and elem.head.rows then
    for _, row in ipairs(elem.head.rows) do
      for _, cell in ipairs(row.cells) do
        walk_cell(cell)
      end
    end
  end

  if elem.bodies then
    for _, body in ipairs(elem.bodies) do
      for _, row in ipairs(body.body) do
        for _, cell in ipairs(row.cells) do
          walk_cell(cell)
        end
      end
      if body.head then
        for _, row in ipairs(body.head) do
          for _, cell in ipairs(row.cells) do
            walk_cell(cell)
          end
        end
      end
    end
  end

  if elem.foot and elem.foot.rows then
    for _, row in ipairs(elem.foot.rows) do
      for _, cell in ipairs(row.cells) do
        walk_cell(cell)
      end
    end
  end

  return elem
end

return M
