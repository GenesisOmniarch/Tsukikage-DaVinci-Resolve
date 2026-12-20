-- Paste the one-line console variant. Select output and copy the lines of TSV.
local r=resolve or Resolve()
local tl=assert(r:GetProjectManager():GetCurrentProject():GetCurrentTimeline())
local markers=tl:GetMarkers()
local frames={}
for f,m in pairs(markers) do if type(f)=='number' and type(m)=='table' and (not TK_COLOR or m.color==TK_COLOR) then frames[#frames+1]=f end end
table.sort(frames)
local out={}
for _,f in ipairs(frames) do
 local m=markers[f]
 local s=(m.note and m.note~='' and m.note or m.name or ''):gsub('[\r\n\t]',' ')
 out[#out+1]=string.format('%d\t%s',f,s)
end
local s=table.concat(out,'\n')
print(s)
if TK_PATH and io then
 local old=io.open(TK_PATH,'rb')
 if old then old:close();error('Choose an unused path') end
 local file=assert(io.open(TK_PATH,'wb'));file:write(s);file:close()
end
