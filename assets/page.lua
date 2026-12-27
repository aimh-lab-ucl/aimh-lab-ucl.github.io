-- Page furniture driven by front matter:
--   banner / banner-alt   illustration directly under the page title
--   role / image / links  header on a person's page
--   date / link           date line on a news item
local function esc(s) return (s:gsub('&','&amp;'):gsub('"','&quot;'):gsub('<','&lt;'):gsub('>','&gt;')) end
local str = pandoc.utils.stringify

local function months(d)
  local names = {'January','February','March','April','May','June','July','August','September','October','November','December'}
  local y, m, day = d:match('(%d+)-(%d+)-(%d+)')
  if not y then return d end
  return tonumber(day) .. ' ' .. names[tonumber(m)] .. ' ' .. y
end

function Pandoc(doc)
  local m = doc.meta
  local input = quarto and quarto.doc and quarto.doc.input_file or ''
  local pre = {}
  if m.banner then
    table.insert(pre, pandoc.RawBlock('html', '<img class="page-banner" src="' .. esc(str(m.banner)) ..
      '" alt="' .. esc(m['banner-alt'] and str(m['banner-alt']) or '') .. '" width="1600" height="213">'))
  end
  if m.role and m.group then
    local h = '<div class="person-header">'
    if m.image then h = h .. '<img src="' .. esc(str(m.image)) .. '" alt="' .. esc(str(m.title)) .. '" width="150" height="150">' else h = h .. '<span></span>' end
    h = h .. '<div><p class="role">' .. esc(str(m.role)) .. '</p>'
    if m.links then
      h = h .. '<p class="person-links">'
      for k, v in pairs(m.links) do h = h .. '<a href="' .. esc(str(v)) .. '">' .. esc(k == 'Profile' and 'UCL profile' or k) .. '</a>' end
      h = h .. '</p>'
    end
    h = h .. '</div></div>'
    table.insert(pre, pandoc.RawBlock('html', h))
  end
  if input:match('news[/\\]posts') and m.date then
    table.insert(pre, pandoc.RawBlock('html', '<p class="pub-meta"><time datetime="' .. esc(str(m.date)) .. '">' .. months(str(m.date)) .. '</time></p>'))
    table.insert(doc.blocks, pandoc.RawBlock('html', '<p><a href="/news/">All news</a></p>'))
  end
  for i = #pre, 1, -1 do table.insert(doc.blocks, 1, pre[i]) end
  return doc
end
