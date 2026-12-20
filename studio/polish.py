"""Typography and timing for the core lyric titles. All controls are embedded in the macro."""
from lyrics import *
classic=('一斉フェード','一字ずつ','追い色','交互に合流','波打ち','奥から手前へ','扇開き')
new_text=tuple(catalog[k] for k in ('A01','A08','A10','B10','B16','B19'))
affected=('基本・歌詞と読み',)+classic+new_text

def replace_all(g,before,after):
    touched=0
    for op,s in g.nodes.items():
        if before in s:
            touched+=1
            g.nodes[op]=s.replace(before,after)
    assert touched,before

def text_edges(g,basic,follow):
    # Use native, behind-fill Text+ outlines. No duplicate raster or blur pass.
    if basic:
        g.default('EdgesCount',1,'TKVoice')
        edge='InkEdge'
        enabled='TKVoice.EdgesCount>0 and TKVoice.EdgeSize>0 and 1 or 0'
    else:
        g.palette('InkGuard','読みやすさ・縁の色',(.025,.039,.085))
        edge='InkGuard'
        enabled='TKVoice.EdgeSize>0 and 1 or 0'
    g.num('EdgeSize','縁の太さ（0でなし）',.046,0,.115)
    g.num('EdgeTone','縁の不透明度',.87,0,1)
    for op in list(g.nodes):
        body=re.fullmatch('Main[0-9]+|(?:Fill)?Letter[0-9]+',op)
        small=re.fullmatch('Kana[0-9]+|(?:Small)?(?:Ruby[0-9]+|Reading)|NoteRow|PreviewRow',op)
        if not body and not small:continue
        idx=3 if follow and body else 2
        w='TKVoice.EdgeSize'+('*1.48' if small else '')
        if idx==3:w='(TKVoice.Rim>0 and .036 or 0)+'+w
        opts=outline(edge,w,idx,enabled)
        opts['Alpha'+str(idx)]='TKVoice.EdgeTone'
        if (basic or follow) and body:
            opts.update(Offset3=pt(0,0),SoftnessX3=0,SoftnessY3=0)
        if basic and body:
            opts.update(Thickness3='TKVoice.EdgeSize+.042',Enabled3='TKVoice.EdgesCount>1 and TKVoice.EdgeSize>0 and 1 or 0',Alpha3='TKVoice.EdgeTone')
        g.set(op,**opts)

def primary(g):
    # Same pitch formula in the anchors and size expressions keeps ruby on its parent.
    replace_all(g,'*0.115*TKVoice.MainScale','*0.161*TKVoice.MainScale')
    replace_all(g,'*0.145*TKVoice.MainScale','*0.164*TKVoice.MainScale')
    replace_all(g,'*0.90)','*1.024)')
    replace_all(g,'0.136 or 0.064','0.136 or 0.070')
    replace_all(g,'0.098 or 0.043','0.098 or 0.058')
    replace_all(g,'*0.034*TKVoice.RubyScale','*0.049*TKVoice.RubyScale')
    replace_all(g,'*.49+em*.51','*.424+em*.51')
    # Note baseline remains clear of both the complete kana line and the translation.
    replace_all(g,'*0.65-Q18*0.67-0.034','*0.50-Q18*0.58-0.021')
    g.default('Style','Demibold')
    g.default('Style','Medium','TKVoice')

def classic_layout(g,name):
    g.default('Style','Demibold')
    g.default('Style','Medium','TKVoice')
    if name=='一斉フェード':g.hide('Motion')
    # Enlarge the optical face inside the existing cell grid. Keep card and arc constraints.
    for i in range(1,13):
        op='Letter'+str(i)
        size=g.get(op,'Size')
        size=size.replace('v and 115 or 139,(v and 616 or 1140)','v and 154 or 196,(v and 828 or 1580)')
        if name=='一字ずつ':
            size=size.replace('return math.max(.0001,em*TKVoice.MainScale/1920)', 'if TKVoice.Flip>0 and TKVoice.Backing>0 then em=em*math.min(1,TKVoice.CardScale/.91)*math.min(1,TKVoice.SpaceRatio/TKVoice.MainScale) end return math.max(.0001,em*TKVoice.MainScale/1920)')
        g.set(op,Size=size)
    # Keep color continuity through a karaoke sweep and avoid reading text hidden by a glyph.
    if name=='追い色':
        for i in range(1,13):
            g.set('FillLetter'+str(i),Center='Letter'+str(i)+'.Center')
        for k,val in zip(['Red1','Green1','Blue1'],(.23,.843,1)):g.default(k,val,'TKVoice')
    if name=='一字ずつ':
        # Animation speed changes must not allow the last card to disappear before flipping.
        replace_all(g,'local last=sat((b-.11*a)/.07)','local last=sat((1-t)/.074)')
        replace_all(g,'local z=sat((u-.046-V.SpacingF*a)/V.Hinge)','local z=sat((math.max(u,t*.992)-.046-V.SpacingF*a)/V.Hinge)')
        replace_all(g,'V.Flip==0 and n>0 and ease','V.Flip==0 and k<=n and ease')
    if name!='一字ずつ':
        for i in range(1,13):
            key='MixLetter'+str(i)
            s=g.get(key,'Blend')
            g.set(key,Blend=s.replace('if n<1 then return 0 end',f'if n<{i} then return 0 end'))
    # The proof layout uses different glyph advances; these replacements are only for the classic grid.
    for j in range(1,5):
        k='Ruby'+str(j)
        s=g.get(k,'Center').replace('em*.49+size*.51','em*.427+size*.51')
        s=s.replace('local em=math.min(115,616/math.max(1,#chars))*TKVoice.MainScale','local em=math.min(154,828/math.max(1,math.min(12,#chars)))*TKVoice.MainScale')
        s=s.replace('if #chars<5 then em=115*TKVoice.MainScale end ','').replace('em*.699+4','em*.445+size*.51+4')
        g.set(k,Center=s)
    # One and two frame edits must still contain a visible frame.
    replace_all(g,'local u=warp(t) local b=warp(1-t)','local short=comp.RenderEnd-comp.RenderStart<2 local u=short and 1 or warp(t) local b=short and 1 or warp(1-t)')
    if name=='一字ずつ':
        replace_all(g,'local last=sat((1-t)/.074)','local last=short and 1 or sat((1-t)/.074)')

def clean_readings(g,legacy):
    g.default('Style','Medium','TKVoice')
    g.set('Reading',CharacterSpacing=1.074)
    g.set('SmallReading',CharacterSpacing=1.074)
    replace_all(g,'math.min(.022,(TKVoice.Vertical>0 and .338 or .68)','math.min(.032,(TKVoice.Vertical>0 and .39 or .76)')
    replace_all(g,'math.min(v and 39 or 46,em*.36)','math.min(v and 49 or 60,em*.39)')
    if legacy:
        g.set('Reading',Center=':local v=TKVoice.Vertical>0 return Point((v and .439 or .5)+TKVoice.OffsetX,(v and .5 or .377)+TKVoice.OffsetY)')

def improve(g,name):
    if name not in affected:return g
    if name=='基本・歌詞と読み':primary(g)
    else:
        if name in classic:classic_layout(g,name)
        clean_readings(g,name in classic)
    text_edges(g,name=='基本・歌詞と読み',name=='追い色')
    # Keep the text fields and the title-specific settings at the top, preserving input IDs.
    front=['Original','Reading','Rubies','ShowKana','ShowRuby','Vertical','Transparent']
    def priority(l):
        src=re.search('Source = "(.*?)"',l)[1]
        if src in front:return front.index(src)
        return len(front)
    g.controls.sort(key=priority)
    return g

