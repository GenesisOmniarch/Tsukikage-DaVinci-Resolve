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
        g.palette('InkGuard','読みやすさ・縁の色',BLACK)
        edge='InkGuard'
        enabled='TKVoice.EdgeSize>0 and 1 or 0'
    g.num('EdgeSize','縁の太さ（0でなし）',.046,0,.115)
    g.num('EdgeTone','縁の不透明度',1,0,1)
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

# Earlier graphs shared one color input between the type and the decoration.
# Leave the original text inputs in place and append controls for the artwork.
accents={
    '一字ずつ': ('会話窓の枠色',GREEN),
    'スクロール歌詞一覧': ('罫線・再生バーの色',GREEN),
    'かな入力と変換': ('下線の色',GREEN),
    '立体押し出し': ('側面の色',GREEN),
    '光の帯': ('反射の色',GREEN),
    'ネオン点灯': ('発光する縁の色',GREEN),
    '二段階リリックモーション': ('輪郭の残像色',GREEN),
}

def split_accents(g,name):
    # Append new controls only after the existing controls have their stable IDs.
    if name=='基本・歌詞と読み':
        for node,key,label in [('Afterimage','InkTrailText','残像の文字色'),('ProofReadout','InkCheck','確認表示の文字色')]:
            g.palette(key,label,WHITE)
            g.set(node,**channels(key))
    if name in accents:
        label,swatch=accents[name]
        g.palette('InkDecor',label,swatch)
        # Keep the face of every Text+ glyph on its editable white swatch.
        for op,body in g.nodes.items():
            if 'InkEcho.' not in body:continue
            if body.startswith('TextPlus '):
                body=re.sub(r'(?m)^(          (?:Red|Green|Blue)[2-8] = Input .*?)InkEcho\.',r'\g<1>InkDecor.',body)
            else:
                body=body.replace('InkEcho.','InkDecor.')
            g.nodes[op]=body
    if name in ('音程ガイド','周波数バーと波形'):
        # The timeline guides have no letters. Keep their white line color independent of note accents.
        g.add('LineInk','Background',**shape,**channels(WHITE,'','TopLeft'))
        for ch,value in zip(('Red','Green','Blue'),WHITE):
            old=f'SourceOp = "TKPen", Source = "{ch}1"'
            new=f'SourceOp = "LineInk", Source = "TopLeft{ch}"'
            g.controls=[line.replace(old,new) for line in g.controls]
            g.default('TopLeft'+ch,value,'LineInk')
        g.rename_color('LineInk','ガイド線の色' if name=='音程ガイド' else '波形の開始色')
        g.rename_color('InkEcho','ノートの色' if name=='音程ガイド' else '波形の終了色')
        for op,body in g.nodes.items():
            if not body.startswith('Background '):continue
            for prev,new in zip(rgb('TKPen'),rgb('LineInk')):
                body=body.replace(prev,new)
            g.nodes[op]=body
    if 'Echo' in g.nodes:
        g.rename_color('InkEcho',{
            'スクロール歌詞一覧':'曲名・前後の歌詞の色',
            '割注':'割注・副題の色',
            'かな入力と変換':'変換候補・副題の色',
            '弾む目印':'目印・副題の色',
            '一字ずつ':'送り記号・副題の色',
        }.get(name,'副題・残像の色'))

def improve(g,name):
    if name=='近接反応':
        text_edges(g,False,False)
        return g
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

