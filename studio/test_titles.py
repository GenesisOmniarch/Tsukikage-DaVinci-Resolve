import zipfile,sys
from pathlib import Path
from audit import run,stub
from polish import affected,root
base=stub.split('for trial=0,7 do')[0]
init="""
local checked=0
local function close(a,b) assert(math.abs(a-b)<.0001,tostring(a)..' != '..tostring(b)) checked=checked+1 end
local function frame(n,t)
 E.comp.RenderEnd=n-1 E.time=t cache={}
end
local function color(node,r,g,b)
 close(node.Red1,r) close(node.Green1,g) close(node.Blue1,b)
end
"""
tests=init+"""
for v=0,1 do
 V.Vertical=v
 for _,n in ipairs({1,2,3,4,6,8,12,18,24,36,48,60,119,240}) do
   for _,delay in ipairs({-5,0,5,12,150}) do
    V.Delay=delay
    if E.PassingBandMask or E.RedStrokeMask or E.LeadingEdgeMask or E.UnderlineMask then
      for j=0,math.ceil(n*.2)-1 do
        frame(n,n-1-j)
        if E.PassingBandMask then
           close(E.OverPassingBand.Blend,0) close(E.OverMixRuby4.Blend,1)
        elseif E.LeadingEdgeMask then
           close(E.OverLeadingEdge.Blend,0) close(E.OverMixRuby4.Blend,1)
        elseif E.RedStrokeMask then
           close(E.OverRedStroke.Blend,1)
           close(v==0 and E.RedStrokeMask.Center.X or E.RedStrokeMask.Center.Y,.5)
        else
           close(E.OverMixRuby4.Center.X,.5) close(E.OverMixRuby4.Center.Y,.5)
           close(E.OverUnderline.Blend,0)
        end
      end
    end
   end
   V.Delay=0
   if E.Letter1 and not E.Gate and not E.RedStrokeMask and not E.Reflected and not V.StepAmount and n<=2 then
       frame(n,0) close(E.MixLetter1.Blend,1) close(E.MixLetter6.Blend,1)
   end
 end
 if E.Tile1 then
    V.Flip=2 V.Hinge=.32 V.SpacingF=.53 V.Tempo=.5 V.Backing=1
    for _,n in ipairs({12,24,48,100}) do
      frame(n,math.floor(.917*(n-1)+.5))
      close(E.Letter6.AngleY,0) close(E.MixLetter6.Blend,1)
    end
 end
 if E.Sweep1 then
   V.Words=2 V.LevelIn=0 V.Beat=1 V.AudioLift=0 V.LevelMode=0
   frame(48,3) local a=E.Letter1.Size
   V.AudioLift=.32 frame(48,3) close(E.Letter1.Size,a)
   V.LevelMode=1 frame(48,3) close(E.Letter1.Size,1.32*a)
   V.LevelMode=0 V.LevelIn=.6 frame(48,3) close(E.Letter1.Size,1.192*a)
 end
end
-- Independent customization must still reach the glyphs in both directions.
for v=0,1 do
 V.Vertical=v V.ShowRuby=1 V.ShowKana=1 V.Delay=0 V.Emphasis=0 V.Words=0
 if E.Sweep1 then V.Wipe=1 V.Red1=1 V.Green1=1 V.Blue1=1 end
 E.TKPen.Red1=.2 E.TKPen.Green1=.3 E.TKPen.Blue1=.4
 E.InkRead.TopLeftRed=.5 E.InkRead.TopLeftGreen=.6 E.InkRead.TopLeftBlue=.7
 E.InkRuby.TopLeftRed=.8 E.InkRuby.TopLeftGreen=.9 E.InkRuby.TopLeftBlue=.1
 frame(120,60)
 color(E.Main01 or E.Letter1,.2,.3,.4)
 color(E.Ruby11 or E.Ruby1,.8,.9,.1)
 if E.Kana01 then
  V.Red1=.6 V.Green1=.1 V.Blue1=.9
  local swatch_trail=E.InkTrailText
  swatch_trail.TopLeftRed=.1 swatch_trail.TopLeftGreen=.4 swatch_trail.TopLeftBlue=.6
  E.InkCheck.TopLeftRed=.6 E.InkCheck.TopLeftGreen=.7 E.InkCheck.TopLeftBlue=.8
  color(E.Kana04,.6,.1,.9)
  color(E.Afterimage,.1,.4,.6)
  color(E.ProofReadout,.6,.7,.8)
 end
 color(E.Kana01 or E.Reading,.5,.6,.7)
 if E.Sweep1 then
  color(E.FillLetter1,1,1,1)
  V.Red1=.6 V.Green1=.1 V.Blue1=.9 V.Wipe=0 V.Words=2
  E.TKPen.Cuts={Value='1 3 5'} E.TKPen.Cues={Value='0 24 48'}
  frame(120,28)
  color(E.Letter1,.2,.3,.4)
  color(E.Letter3,.6,.1,.9)
 end
end
return tostring(checked)
"""

# Check that changing the fill never overrides the outline or the other speaker.
palette_tests=init+"""
local function swatch(node,r,g,b)
 node.TopLeftRed=r node.TopLeftGreen=g node.TopLeftBlue=b
end
local function edged(node)
 color(node,.2,.3,.4)
 close(node.Red2,.8) close(node.Green2,.1) close(node.Blue2,.6)
end
for v=0,1 do
 V.Vertical=v
 E.TKPen.Red1=.2 E.TKPen.Green1=.3 E.TKPen.Blue1=.4
 frame(72,54)
 if E.Message1 then
  swatch(E.ReplyText,.7,.5,.3) swatch(E.ChatEdge,.8,.1,.6)
  edged(E.Message1) color(E.Message2,.7,.5,.3)
 elseif E.FrameEdge then
  swatch(E.FrameEdge,.8,.1,.6) edged(E.Voice1)
 elseif E.PaperEdge or E.InkDecor then
  swatch(E.PaperEdge or E.InkDecor,.8,.1,.6) edged(E.Letter1)
 elseif E.SongText then
  swatch(E.Ivory,.7,.5,.3) swatch(E.Brass,.1,.6,.8)
  color(E.SongText,.7,.5,.3) color(E.ArtistText,.1,.6,.8)
 elseif E.PartName then
  swatch(E.PartText,.7,.5,.3) color(E.PartName,.7,.5,.3)
 elseif E.ASCIIInk then
  swatch(E.ASCIIInk,.7,.5,.3) color(E.Symbol1,.7,.5,.3)
 elseif E.InkStroke1 then
  close(E.InkStroke1.TopLeftRed,.2) close(E.InkStroke1.TopLeftGreen,.3) close(E.InkStroke1.TopLeftBlue,.4)
 else
  error('Missing color test')
 end
end
return tostring(checked)
"""
palettes={
    'Titles': ('メッセージ画面','漫画のコマ割り','紙片のコラージュ','ネオン点灯','筆順で描く'),
    'Effects': ('音楽プレイヤー','合唱の立ち絵とパート','文字絵'),
}


active_tests=init+"""
-- Check the actual default animation before replacing any swatches.
for v=0,1 do
 V.Vertical=v V.ShowKana=1 V.ShowRuby=1
 frame(72,30)
 color(E.TKPen,1,1,1)
 local edge=E.InkEdge or E.InkGuard
 close(edge.TopLeftRed,0) close(edge.TopLeftGreen,0) close(edge.TopLeftBlue,0)
 if E.Main01 then
  close(V.Emphasis,1)
  color(E.Main01,1,1,1) color(E.Main03,0,1,0)
  color(E.Kana04,0,1,0) color(E.Ruby11,1,1,1)
  frame(72,57) color(E.Main03,1,1,1) color(E.Main05,0,1,0)
 elseif E.Sweep1 then
  color(E.Letter3,0,1,0) color(E.Letter4,1,1,1)
  V.Words=2 E.TKPen.Cues={Value='0 24 48'}
  frame(72,32) color(E.Letter1,1,1,1) color(E.Letter3,0,1,0)
  frame(72,57) color(E.Letter3,1,1,1) color(E.Letter5,0,1,0)
  V.Words=0
 elseif E.Touch then
  frame(72,0) color(E.Letter1,1,1,1)
  frame(72,32) color(E.Letter3,0,1,0) color(E.Letter6,1,1,1)
  frame(72,71) color(E.Letter1,1,1,1) color(E.Letter3,1,1,1) color(E.Letter6,1,1,1)
 else
  error('Missing animation')
 end
end
return tostring(checked)
"""


def run_tests(bundle):
    with zipfile.ZipFile(bundle) as src:
        cases=[('Titles',name,tests) for name in affected]
        cases.extend(('Titles',name,active_tests) for name in ('基本・歌詞と読み','追い色','近接反応'))
        for category,names in palettes.items():
            cases.extend((category,name,palette_tests) for name in names)
        n=0
        for category,name,suite in cases:
            code=src.read(f'Edit/{category}/月影/{name}.setting').decode()
            try:v=run(base.replace('SCRIPT',code)+suite)
            except Exception as e:raise RuntimeError(name+' '+str(e)) from None
            print(name,v)
            n+=int(v)
        print('Assertions',n)
    assert n==11576


if __name__=='__main__':
    if not __debug__: raise SystemExit('Run without optimization')
    run_tests(Path(sys.argv[1]) if len(sys.argv)>1 else root/'work/TSUKIKAGE.drfx')
