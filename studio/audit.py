"""Evaluate actual .setting tables via Lua 5.1. No claim of Fusion rasterization."""
from pathlib import Path
import re
root=Path(__file__).resolve().parents[1]
import ctypes as C,os
dll=Path(os.getenv('TSUKIKAGE_LUA') or Path(os.environ.get('ProgramFiles',''))/'Blackmagic Design/DaVinci Resolve/lua5.1.dll')
if not dll.is_absolute() or not dll.is_file():
    raise SystemExit('Resolve の lua5.1.dll が見つかりません。環境変数 TSUKIKAGE_LUA にファイルの場所を指定してください。')
lib=C.CDLL(str(dll))
lib.luaL_newstate.restype=C.c_void_p
lib.luaL_openlibs.argtypes=[C.c_void_p]
lib.luaL_loadbuffer.argtypes=[C.c_void_p,C.c_char_p,C.c_size_t,C.c_char_p]
lib.lua_pcall.argtypes=[C.c_void_p,C.c_int,C.c_int,C.c_int]
lib.lua_tolstring.argtypes=[C.c_void_p,C.c_int,C.c_void_p];lib.lua_tolstring.restype=C.c_char_p
lib.lua_close.argtypes=[C.c_void_p]
def run(text):
    L=lib.luaL_newstate()
    lib.luaL_openlibs(L)
    s=text.encode()
    if lib.luaL_loadbuffer(L,s,len(s),b'test') or lib.lua_pcall(L,0,1,0):
        err=lib.lua_tolstring(L,-1,None).decode('utf8','replace')
        lib.lua_close(L)
        raise RuntimeError(err)
    out=lib.lua_tolstring(L,-1,None).decode('utf8','replace')
    lib.lua_close(L)
    return out
stub=r"""
local function ctor(t) return t end
local d=setmetatable({ordered=function() return ctor end},{__index=function() return ctor end})
d.TextPlus=function(t) t.isText=true return t end
local f=assert(loadstring('return '..[======[SCRIPT]======]))
setfenv(f,d)
local o=f()
local macro=o.Tools.TSUKIKAGE or o.Tools.Template
local tools=macro.Tools
local E={math=math,string=string,table=table,tonumber=tonumber,tostring=tostring,ipairs=ipairs,pairs=pairs,type=type,Point=function(x,y) return {X=x,Y=y} end,Text=function(t) return t end,comp={RenderStart=0,RenderEnd=149}}
local cache={}
local todo={}
local count=0
local active={}
local function node(name,t)
 local code={}
 for k,a in pairs(t.Inputs or {}) do
  if a.Expression then
   local s=a.Expression
   if s:sub(1,1)==':' then s=s:sub(2) else s='return '..s end
   local fn=assert(loadstring(s,'='..name..'.'..k))
   setfenv(fn,E)
   code[k]=fn
   todo[#todo+1]={name,k}
  elseif a.SourceOp then assert(tools[a.SourceOp],name..'.'..k..' bad link') end
 end
 return setmetatable({}, {__index=function(_,k)
    local id=name..'.'..k
    if cache[id]~=nil then return cache[id] end
    local inp=t.Inputs[k]
    if not inp then return nil end
    local v=inp.Value
    if code[k] then
      assert(not active[id],id..' cycle')
      active[id]=true
      local ok,val=pcall(code[k])
      active[id]=nil
      assert(ok,id..' '..tostring(val))
      assert(val~=nil,id)
      v=val
      if type(v)=='number' then assert(math.abs(v)<1e9,id) end
      if type(v)=='table' and v.X then assert(math.abs(v.X)<20 and math.abs(v.Y)<20,id) end
      count=count+1
    end
    if k=='StyledText' or (t.UserControls and t.UserControls[k] and t.UserControls[k].LINKID_DataType=='Text') then v={Value=v} end
    cache[id]=v
    return v
 end})
end
for name,t in pairs(tools) do E[name]=node(name,t) end
for k,c in pairs(macro.Inputs) do
 local t=assert(tools[c.SourceOp],c.SourceOp)
 assert(t.Inputs[c.Source] or c.Source=='Input',c.SourceOp..'.'..c.Source)
 if c.Source=='ShowKana' then assert(c.Default==0 and t.Inputs.ShowKana.Value==0) end
end
assert(tools[macro.Outputs.MainOutput1.SourceOp])
local V=E.TKVoice
-- Evaluate every primary fill, including hidden layers, whenever timing or layout changes.
-- Outline, shadow, background and material inputs remain independently colored.
local typeNodes={}
for name,tool in pairs(tools) do
 if tool.isText then typeNodes[#typeNodes+1]=name end
end
local function white(name,field)
 local value=E[name][field]
 assert(type(value)=='number' and math.abs(value-1)<1e-8,name..'.'..field..' is not white')
end
-- The three color animations interpolate only between white and green.
local function fill(id)
 local t=E[id]
 local basic=E.Main01 and (id=='TKVoice' or id:match('^Main%d+$') or id:match('^Kana%d+$'))
 local follow=E.Sweep1 and (id=='TKVoice' or id:match('^Letter%d+$') or id:match('^FillLetter%d+$'))
 local near=E.Touch and id:match('^Letter%d+$')
 if basic or follow or near then
  assert(math.abs(t.Green1-1)<1e-8 and t.Red1>=-1e-8 and t.Red1<=1+1e-8,id..' highlight range')
  assert(math.abs(t.Red1-t.Blue1)<1e-8,id..' highlight hue')
 else
  white(id,'Red1') white(id,'Green1') white(id,'Blue1')
 end
end
for trial=0,7 do
 V.Vertical=trial%2
 if trial>=2 then
  V.ShowKana=trial<4 and 1 or 0 V.ShowRuby=1 V.Wipe=1 V.Rim=1 V.Arc=360 V.Defocus=5 V.Cycle=2
  V.Curve=(trial-2)%4 V.Dialogue=1 V.Transparent=1 V.NoteMode=trial%6 V.LineMode=trial%3 V.EdgesCount=2 V.Shade=2 V.Safe=1 V.Canvas=trial%3
  V.Transition=(trial-2)%4 V.Display=trial%3 V.Pattern=trial%3 V.Texture=(trial-2)%4 V.GlitchMode=(trial-2)%4 V.Petals=math.min(4,trial-2) V.AutoBeat=0
  V.Words=trial%3 V.AudioLift=.26 V.Beat=.7 V.Poster=1 V.Finish=trial%3 V.Drips=.2 V.Phase=trial%4
  V.FormatPhoto=trial%5 V.Print=trial%3 V.ScrollLED=trial%2 V.ManualRoute=trial%2 V.Scan=trial%2 V.Solo=1 V.Seat=2
  V.Behind=1
  V.Flip=1+math.floor((trial-2)/2)%2 V.Backing=trial<6 and 1 or 0 V.Backwards=trial>5 and 1 or 0
  V.Alphabet=trial%3 V.StartGlyph=trial*3 V.Negative=trial%2
  if E.TKPen then
   local s='きょっ、今日。'
   E.TKPen.Original={Value=s} E.TKPen.Reading={Value=s} E.TKPen.Rubies={Value='5:2:きょっ、。'} E.TKPen.StyledText={Value=s}
   E.TKPen.LineStarts={Value=''} E.TKPen.MoraStarts={Value=''} E.TKPen.Parents={Value=''}
   E.TKPen.Cuts={Value='1 3 5'} E.TKPen.Cues={Value='0 25 70'}
   E.TKPen.Verse={Value=trial==4 and '' or trial==5 and string.rep('光',50) or '月を ほどいて　夜を渡る'}
  end
 end
 for _,time in ipairs({0,1,11,26,54,85,119,148,149}) do
  E.time=time cache={}
  for _,a in ipairs(todo) do local z=E[a[1]][a[2]] end
  for _,id in ipairs(typeNodes) do fill(id) end
  if E.InkStroke1 then
   white('InkStroke1','TopLeftRed') white('InkStroke1','TopLeftGreen') white('InkStroke1','TopLeftBlue')
  end
  if E.Tile1 and trial>=2 then
    local head=V.Backwards>0 and 7 or 1
    local tail=8-head
    if time==26 then
      local k=E['Letter'..head]
      assert(E['MixLetter'..head].Blend>.99 and E['MixLetter'..tail].Blend==0)
      assert((V.Flip==1 and k.AngleX>0 and k.AngleY==0) or (V.Flip==2 and k.AngleY<0 and k.AngleX==0))
      assert(E.OverTile1.Blend==V.Backing and E.OverTile8.Blend==0)
    end
    if time==119 then
      assert(E.MixLetter1.Blend==1 and E.MixLetter7.Blend==1)
      assert(E.Letter1.AngleX==0 and E.Letter7.AngleY==0)
    end
  end
  if E.InkMode and trial>=2 then
    assert(E.InkMode.Mix==(V.Alphabet>0 and 1 or 0))
    assert(E.Mosaic.NumberIn3==(trial==4 and 1 or trial==5 and 32 or 10))
    assert(E.GlyphCell0.StyledText.Value==(trial==5 and '光' or '月'))
    if trial<4 then assert(E.GlyphCell9.StyledText.Value=='る') end
  end
  if trial==3 and time==54 and E.Main01 then
    assert(E.Main02.Center.X>E.Main01.Center.X and E.Main03.Center.X>E.Main01.Center.X)
    assert(E.Kana02.Center.X>E.Kana01.Center.X and E.Ruby12.Center.X>E.Ruby11.Center.X)
    assert(E.Main04.StyledText.Value=='︑',E.Main04.StyledText.Value)
  end
 end
end
return tostring(count)
"""
def verify(files):
    results={}
    for n,b in files.items():
        if n.endswith('.setting'):
            s=b.decode('utf8')
            assert not re.search(r'= (Loader|MediaIn|Saver) \{',s)
            assert len(set(re.findall('^        (\\w+) = InstanceInput ',s,re.M)))==s.count(' = InstanceInput ')
            try:results[Path(n).stem]=int(run(stub.replace('SCRIPT',s)))
            except Exception as ex:raise RuntimeError(n+' '+str(ex)) from None
        elif n.endswith('.lua'):
            run("assert(loadstring([====["+b.decode()+"]====])) return 'ok'")
        elif n.endswith('.py'):compile(b,n,'exec')
    print('Lua',len(results),sum(results.values()))
    return results
if __name__=='__main__':
    from build import make
    verify(make())

