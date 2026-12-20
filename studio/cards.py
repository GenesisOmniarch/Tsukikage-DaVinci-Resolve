"""Card animation and lyric-based character art."""
from frames import *

def cards():
    g=extend('一字ずつ')
    g.num('Flip','カード反転　0切 1上下 2左右',0,0,2,True)
    g.num('Hinge','反転時間（尺に対する割合）',.19,.055,.32)
    g.num('SpacingF','順送りの長さ（尺に対する割合）',.42,0,.53)
    g.num('CardScale','札の大きさ',.90,.6,1.1)
    g.num('Backing','札を表示',1,0,1,True)
    g.palette('CardStock','札の表',(.103,.214,.31))
    g.palette('Verso','札の裏',(.818,.552,.278))
    g.palette('Spine','裏の箔線',(.99,.879,.62))
    # Independent hinges. Define the plate centres from the baseline, not the offset for small kana.
    for i in range(1,13):
        op='Letter'+str(i)
        mix='Mix'+op
        old=g.get(mix,'Blend')
        pre=old.split(' if mode==1 then return ease(')[0].replace('if n<1 then return 0 end','')
        pre=pre[1:]+f""" local V=TKVoice local k={i} local active=n>=k and V.Flip>0 local z=sat((u-.046-V.SpacingF*a)/V.Hinge) local h=z*z*(3-2*z) local angle=(1-h)*180 local side=h<.5 local c=math.abs(math.cos(angle*math.pi/180)) local last=sat((b-.11*a)/.07) local alpha=sat(u/.045)*last local step=math.min(v and 149 or 180,(v and 800 or 1480)/math.max(n,1)) local d=(k-(n+1)/2)*step*V.SpaceRatio local x=(v and 1026 or 960+d)/1920+V.OffsetX local y=1-(v and 540+d or 500)/1080+V.OffsetY local s=step*V.CardScale*math.min(V.SpaceRatio,V.MainScale)/1920 local w=s*(V.Flip==2 and c or 1) local ht=s*1.77778*(V.Flip==1 and c or 1) """
        g.end='MixEcho' if i==1 else 'MixLetter'+str(i-1)
        tag='Tile'+str(i)
        g.rect(tag,.5,.5,lua(pre,'math.max(.00001,w)'),lua(pre,'math.max(.00001,ht)'),
               [lua(pre,f'(side and {a} or {b})*(.53+.47*c)') for a,b in zip(rgb('Verso'),rgb('CardStock'))],
               lua(pre,'active and alpha*V.Backing or 0'),CornerRadius=.12)
        g.set(tag+'Mask',Center=lua(pre,pt('x','y')))
        g.rect('Foil'+str(i),.5,.5,lua(pre,'math.max(.00001,w*.75)'),lua(pre,'math.max(.00001,ht*.75)'),'Spine',lua(pre,'active and side and V.Backing*alpha*c*.94 or 0'),Solid=0,BorderWidth=.00105,CornerRadius=.1)
        g.set('Foil'+str(i)+'Mask',Center=lua(pre,pt('x','y')))
        g.set(mix,Background=link(g.end),Blend=lua(pre,'active and (side and 0 or alpha) or (V.Flip==0 and n>0 and ease((u-.37*a)/.075)*ease((b-.11*a)/.07) or 0)'))
        g.set(op,AngleX=lua(pre,'active and V.Flip==1 and not side and angle or 0'),AngleY=lua(pre,'active and V.Flip==2 and not side and -angle or 0'))
    g.end='OverPrompt'
    return g

def verse_ink():
    g=ascii_ink()
    legacy=g.end
    g.text('Verse','文字絵の歌詞（最大32字）','月をほどいて夜を渡る',2)
    g.num('Alphabet','描画　0記号 1歌詞 2歌詞と元の色',0,0,2,True)
    g.num('ContrastInk','歌詞の濃淡',1.18,.1,4)
    g.num('StartGlyph','歌詞の開始位置',0,0,31,True)
    g.default('Font','Yu Gothic');g.default('Style','Bold')
    g.show('TKPen','Font','歌詞の書体','ControlGroup = 72, ')
    g.show('TKPen','Style','','ControlGroup = 72, ')
    # 8 x 4 glyph atlas covering a phrase in reading order. Empty/whitespace-only input falls back to 月.
    g.end='EmptyBase'
    pre=clock+strings+"local s=TKPen.Verse.Value:gsub('%s',''):gsub('　','') local a=chars(s) local count=math.max(1,math.min(32,#a)) "
    for k in range(32):
        name='GlyphCell'+str(k)
        g.mix(g.label(name,lua(pre,f"Text(a[{k+1}] or '月')"),.103,pt((k%8+.5)/8,(3-k//8+.5)/4),[1,1,1]))
    atlas=g.end
    g.end='InA'
    # Atlas samples in logical square cells. Repeating by the real length avoids padding glyphs.
    rows='math.max(1,math.floor(TKVoice.Across*TKPen.Height/math.max(1,TKPen.Width)+.5))'
    xy='(floor(x*n1)+.5)/n1,(floor(y*n4)+.5)/n4'
    inter=[f'sqrt(max(0,get{c}1b({xy})))' for c in 'rgb']+['floor(x*n1)+(n4-1-floor(y*n4))*n1+n2']
    layer(g,'Mosaic',[f'i{k}' for k in (1,2,3)]+['(i4-floor(i4/n3)*n3+.5)/32'],['TKVoice.Across','TKVoice.StartGlyph',lua(pre,'count'),rows],inter)
    inter=['floor(a1*32)','x*n1-floor(x*n1)','y*n2-floor(y*n2)']
    coords='(i1-floor(i1/8)*8+i2)*.125,(3-floor(i1/8)+i3)*.25'
    layer(g,'GlyphMap',['r1','g1','b1',f'geta2b({coords})'],['TKVoice.Across',rows],inter,atlas)
    tintvars=rgb('ASCIIInk')+rgb('ASCIIPaper')
    inter=['min(1,max(0,(.27*r1+.63*g1+.10*b1)))','min(1,max(0,n7*(n8+(1-2*n8)*(.27*r1+.63*g1+.10*b1))))']
    layer(g,'PenPlot',[f'{bg}*(1-i2*a1)+{fg}*i2*a1' for bg,fg in zip(('n4','n5','n6'),('n1','n2','n3'))]+['1'],tintvars+['TKVoice.ContrastInk','TKVoice.Negative'],inter)
    g.end='GlyphMap'
    layer(g,'Chromatic',[f'{bg}*(1-a1)+a1*min(1,n4*(n5+(1-2*n5)*{c}))' for bg,c in zip(('n1','n2','n3'),('r1','g1','b1'))]+['1'],rgb('ASCIIPaper')+['TKVoice.ContrastInk','TKVoice.Negative'])
    g.end=g.add('GlyphPalette','Dissolve',Background=link('PenPlot'),Foreground=link('Chromatic'),Mix='TKVoice.Alphabet==2 and 1 or 0')
    layer(g,'RestoreMatte',[f'{c}2*(1-n1)+a2*{c}1*n1' for c in 'rgb']+['a2'],['TKVoice.Strength'],second='InA')
    g.end=g.add('InkMode','Dissolve',Background=link(legacy),Foreground=link('RestoreMatte'),Mix='TKVoice.Alphabet>0 and 1 or 0')
    return g
