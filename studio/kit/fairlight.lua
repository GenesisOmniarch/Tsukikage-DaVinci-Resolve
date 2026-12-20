-- Bake one channel from a media-pool source. Never leave a live Fairlight input on the title.
local tl=assert(resolve:GetProjectManager():GetCurrentProject():GetCurrentTimeline())
local list=tl:GetSelectedClips()
assert(#list==1,'Select one video clip')
local clip=list[1]
local a=assert(tl:GetItemListInTrack('audio',TK_TRACK or 1)[TK_CLIP or 1],'No source')
local media=assert(a:GetMediaPoolItem())
local c=assert(clip:GetFusionCompByIndex(TK_COMP or 1))
local t=assert(c:FindTool('TKVoice'))
local id=TK_PARAM or 'Beat'
assert(t[id] and t:GetInput(id)~=nil,'Check parameter name')
assert(not t[id]:GetConnectedOutput(),'Already connected')
local n=clip:GetDuration()
local first=tonumber(TK_FIRST) or tonumber(c:GetAttrs().COMPN_RenderStart) or 0
local at=clip:GetStart()-a:GetStart()
local offset=tonumber(TK_OFFSET) or (a:GetLeftOffset() or 0)
assert(at+n>0 and at<a:GetDuration(),'Audio and video must overlap')
local keys={}
local b
c:StartUndo('TSUKIKAGE Audio')
local ok,err=pcall(function()
 b=assert(c:AddTool('FairlightAnimator',-32768,-32768))
 assert(b:SetInput('ClipName',media:GetName()))
 assert(b:SetInput('MediaID',media:GetMediaId()))
 b:SetInput('Scale',TK_GAIN or 1)
 b:SetInput('Offset',0)
 local duration=a:GetDuration()
 local peak=0
 for f=0,n-1 do
  local source=at+f
  local v=0
  if source>=0 and source<duration then v=assert(tonumber(b.Value[source+offset]),'No audio sample') end
  assert(v==v and math.abs(v)<1e6,'Invalid audio value')
  peak=math.max(peak,math.abs(v))
  keys[first+f]={v,Flags={Linear=true}}
 end
 assert(peak>0,'Silent or unavailable source')
end)
if b then
 local removed=pcall(function() b:Delete() end)
 if not removed then removed=pcall(function() c:DeleteTool(b) end) end
 if not removed then ok=false err='Cannot release audio reader' end
end
if ok then
 ok,err=pcall(function()
  local curve=assert(c:BezierSpline())
  t[id]=curve
  assert(t[id]:GetConnectedOutput(),'Could not connect curve')
  assert(curve:SetKeyFrames(keys,true)~=false,'Could not write keys')
  for _,f in ipairs({first,first+math.floor(n/2),first+n-1}) do
   assert(math.abs(curve.Value[f]-keys[f][1])<.0001,'Key verification failed')
  end
  if id=='Beat' then t:SetInput('AutoBeat',0) end
  if id:match('^Band') then t:SetInput('PreviewBeat',0) end
  print('Audio keys',id,n,first,t[id][first],t[id][first+math.min(n-1,6)])
 end)
end
c:EndUndo(ok)
if not ok then error(err) end
