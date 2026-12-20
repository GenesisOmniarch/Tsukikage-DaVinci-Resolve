import zipfile,sys
from pathlib import Path
from audit import run,stub
from polish import affected,classic,root
base=stub.split('for trial=0,7 do')[0]
tests="""
local checked=0
local function close(a,b) assert(math.abs(a-b)<.0001,tostring(a)..' != '..tostring(b)) checked=checked+1 end
local function frame(n,t)
 E.comp.RenderEnd=n-1 E.time=t cache={}
end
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
return tostring(checked)
"""

def run_tests(bundle):
    with zipfile.ZipFile(bundle) as src:
        n=0
        for name in affected:
         code=src.read('Edit/Titles/月影/'+name+'.setting').decode()
         try:v=run(base.replace('SCRIPT',code)+tests)
         except Exception as e:raise RuntimeError(name+' '+str(e)) from None
         print(name,v)
         n+=int(v)
        print('Assertions',n)


    assert n==11058


if __name__=='__main__':
    if not __debug__: raise SystemExit('Run without optimization')
    run_tests(Path(sys.argv[1]) if len(sys.argv)>1 else root/'work/TSUKIKAGE.drfx')
