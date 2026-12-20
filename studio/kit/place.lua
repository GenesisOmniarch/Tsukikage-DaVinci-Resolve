-- The pack must be installed. This script only edits its newly created timeline.
local plan={
--PLAN--
}
local fps=30
local app=resolve or fusion:GetResolve()
local project=assert(app:GetProjectManager():GetCurrentProject())
local pool=project:GetMediaPool()
local actual=tonumber(tostring(project:GetSetting('timelineFrameRate')):match('[%d.]+'))
assert(math.abs(actual-fps)<.002,'Project frame rate mismatch')
assert(#plan>0,'No rows')
local tl=assert(pool:CreateEmptyTimeline('TSUKIKAGE '..tostring(project:GetTimelineCount()+1),'00:00:00:00'))
assert(project:SetCurrentTimeline(tl))
local first=tl:GetStartFrame()
local rate=math.floor(fps+.5)
local function tc(n)
 local s=math.floor(n/rate)
 return string.format('%02d:%02d:%02d:%02d',math.floor(s/3600),math.floor(s/60)%60,s%60,n%rate)
end
local prev=first
for i,r in ipairs(plan) do
 local start=first+r[1]
 local finish=start+r[2]
 assert(tl:SetCurrentTimecode(tc(prev)),'Timecode '..i)
 local item=assert(tl:InsertFusionTitleIntoTimeline(r[3]),r[3])
 assert(item:GetStart()==prev,'Insert offset '..i)
 if item:GetEnd()~=finish then assert(item:SetEnd(finish),'SetEnd '..i) end
 if start>prev then assert(item:SetStart(start),'SetStart '..i) end
 assert(item:GetStart()==start and item:GetDuration()==r[2],'Duration '..i)
 local comp=assert(item:GetFusionCompByIndex(1))
 for _,a in ipairs(r[4]) do
  local t=comp:FindTool(a[1])
  if t and t[a[2]] and t:GetInput(a[2])~=false then assert(t:SetInput(a[2],a[3])~=false,a[2]) end
 end
 prev=finish
end
tl:SetCurrentTimecode(tc(first+plan[1][1]+math.floor(plan[1][2]*.5)))
print('TSUKIKAGE OK',#plan)
