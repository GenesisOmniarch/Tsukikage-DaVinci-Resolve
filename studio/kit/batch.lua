-- Dry run by default. Operates only on selected clips in the current timeline.
local r=resolve or Resolve()
local tl=assert(r:GetProjectManager():GetCurrentProject():GetCurrentTimeline())
local change=TK_SET or {ShowKana=0}
local source=TK_FROM
local apply=TK_APPLY==true
TK_APPLY=false
local function find(comp)
 for _,tool in pairs(comp:GetToolList(false)) do
  if type(tool)=='userdata' and tool.Name and tool.Name:match('^TSUKIKAGE') then return tool end
 end
end
local n=0
for _,clip in ipairs(tl:GetSelectedClips()) do
 for i=1,clip:GetFusionCompCount() do
  local comp=clip:GetFusionCompByIndex(i)
  local tool=find(comp) or comp:FindTool('TKVoice')
  if tool then
   local map={}
   for _,c in pairs(tool:GetInputList()) do
    if type(c)=='userdata' then
     local a=c:GetAttrs();local name=a.INPS_Name
     if name then map[name]=a.INPS_ID end
     if a.INPS_ID then map[a.INPS_ID]=a.INPS_ID end
    end
   end
   local ops={}
   for k,v in pairs(change) do
    local id=map[k] or map[({ShowKana='全文の読み',Vertical='縦組み',ShowRuby='小ルビ',Transparent='背景透過',Original='01  原詞'})[k]]
    local target=tool
    if k=='Original' and comp:FindTool('Template') and comp:FindTool('TKPen') then
     target=comp:FindTool('TKPen')
     id='StyledText'
    end
    if not id then
     local node,key=k:match("^(%w+)%.(%w+)$")
     target=comp:FindTool(node or (type(v)=="string" and "TKPen" or "TKVoice"))
     if target and target[key or k] and target:GetInput(key or k,comp.CurrentTime)~=false then id=key or k end
    end
    if id then
     local old=target:GetInput(id,comp.CurrentTime)
     if source and type(old)=='string' and type(v)=='string' then
       local pattern=source:gsub('(%W)','%%%1')
       v=old:gsub(pattern,function() return v end)
     end
     print('Edit',n+1,k,type(old)=='string' and '[text]' or old,'->',type(v)=='string' and '[text]' or v)
     ops[#ops+1]={id,v,target};n=n+1
    else print('Skipped',k) end
   end
   if apply and #ops>0 then
    comp:StartUndo('TSUKIKAGE')
    local ok,err=pcall(function()
     for _,op in ipairs(ops) do assert(op[3]:SetInput(op[1],op[2],comp.CurrentTime)~=false) end
    end)
    comp:EndUndo(ok)
    if not ok then error(err) end
   end
  end
 end
end
print(apply and 'Applied' or 'Preview',n)

