from graph import *
def outline(col,width=.035,i=2,yes=1):
    a=str(i)
    return {'Enabled'+a:yes,'ElementShape'+a:1,'Thickness'+a:width,**channels(col,a)}
def basic():
    g=Graph('基本・歌詞と読み')
    g.num('NoteMode','注記　0切 1訳 2ローマ字 3コード 4圏点 5傍線',0,0,5,True)
    for k,l in [('Trans','訳詞'),('Roman','ローマ字'),('Chords','コード名'),('Parts','パート順（例 ABBA）')]:g.text(k,l)
    g.num('LineMode','行配置　0一行 1交互 2先読み',0,0,2,True)
    g.num('BX','Bの左右',0,-.45,.45);g.num('BY','Bの上下',0,-.45,.45)
    g.palette('InkB','パートB',(.35,.84,1))
    g.palette('InkEdge','内縁',(.07,.08,.17));g.palette('InkOuter','外縁',(.92,.64,.44))
    g.num('EdgesCount','縁の数',0,0,2,True);g.num('Shade','影　0切 1通常 2長い影',0,0,2,True)
    g.num('Canvas','画面比　0自動 1縦長 2正方形',0,0,2,True);g.num('Safe','SNS安全領域を表示',0,0,1,True)
    ar='(TKPen.Width/math.max(1,TKPen.Height))'
    b="(TKPen.Parts.Value:sub(Q1[2],Q1[2])=='B')"
    shift="(TKVoice.LineMode==1 and (Q1[2]%2==1 and 1 or -1) or 0)"
    dx=f"({b} and TKVoice.BX or 0)+(TKVoice.Vertical>0 and .115*{shift} or 0)"
    dy=f"({b} and TKVoice.BY or 0)+(TKVoice.Vertical==0 and .17*{shift} or 0)"
    for op in list(g.nodes):
        if re.fullmatch('(Main|Kana|Ruby)[0-9]+',op):
            s=g.nodes[op].replace('TKPen.Width/math.max(1,TKPen.Height)',ar)
            s=s.replace('or 1)*0.82','or (TKVoice.Canvas==0 and 1 or math.min(1,(TKVoice.Canvas==1 and .5625 or 1)*TKPen.Height/math.max(1,TKPen.Width))))*0.82')
            g.nodes[op]=s.replace('TKVoice.OffsetX','(TKVoice.OffsetX+'+dx+')').replace('TKVoice.OffsetY','(TKVoice.OffsetY+'+dy+')')
            if op.startswith('Main'):
                for k,col in zip(['Red1','Green1','Blue1'],rgb('InkB')):
                    g.set(op,**{k:g.get(op,k).replace('TKPen.'+k,f'({b} and {col} or TKPen.{k})')})
                g.set(op,**outline('InkEdge',.035,2,'TKVoice.EdgesCount>0 and 1 or 0'),**outline('InkOuter',.077,3,'TKVoice.EdgesCount>1 and 1 or 0'))
                for a in range(4,9):
                    g.set(op,**{'Enabled'+str(a):'TKVoice.Shade>='+('1' if a==4 else '2')+' and 1 or 0','ElementShape'+str(a):0,'Offset'+str(a):pt((a-3)*.032,(3-a)*.038),'Alpha'+str(a):.65,**channels((.012,.02,.055),str(a))})
    pre=rows.replace('*V.Tempo','')+f"local Q1={{f,j}} local x=.5+V.OffsetX+{dx} local y=.5+V.OffsetY+{dy} local a=V.NoteMode local p=split((a==1 and TKPen.Trans.Value or a==2 and TKPen.Roman.Value or TKPen.Chords.Value))[j] or '' if a>=4 then p=string.rep(a==4 and '・' or '―',math.min(12,#chars(s))) end local h=a>=3 and .19 or -.25 "
    g.mix(g.label('NoteRow',lua(pre,"Text(vt(p))"),lua(pre,"math.min(a>=4 and .065 or .031,(v and .4 or .75)/math.max(1,#chars(p)))"),lua(pre,pt('x+(v and h*.67 or 0)','y+(v and 0 or h)')),'InkRead'),'TKVoice.NoteMode>0 and 1 or 0')
    g.mix(g.label('PreviewRow',lua(pre,"Text(vt(L[j+1] or ''))"),lua(pre,"math.min(.036,(v and .42 or .77)/math.max(1,#chars(L[j+1] or '')))"),lua(pre,pt('x-(v and .23 or 0)','y-(v and 0 or .34)'))), 'TKVoice.LineMode==2 and .39 or 0')
    # Reframe once. Avoid making the frame format of every individual Text+ depend on the controls.
    g.fx('OutputFrame','Crop',KeepCentered=1,XSize='TKVoice.Canvas==0 and TKPen.Width or math.floor(TKPen.Height*(TKVoice.Canvas==1 and .5625 or 1)+.5)',YSize='TKPen.Height')
    for a,(x,y,w,h) in enumerate([(.49,.88,.78,.003),(.49,.21,.78,.003),(.10,.545,.002,.67),(.88,.545,.002,.67)]):
        g.rect('Safe'+str(a),x,y,w,h,'InkGuide','TKVoice.Safe*.8')
        g.set('Safe'+str(a),UseFrameFormatSettings=0,Width='OutputFrame.XSize',Height='TKPen.Height')
    return g
def extend(name):
    if name=='基本・歌詞と読み':return basic()
    g=Graph(name)
    if name.startswith('背景'):
        g.num('Cycle','ループ周期（秒、0で切）',0,0,60);g.num('Rate','フレームレート',30,1,120)
        term='(time-comp.RenderStart-TKVoice.Delay)*TKVoice.Tempo/math.max(1,comp.RenderEnd-comp.RenderStart)'
        for op in g.nodes:g.nodes[op]=g.nodes[op].replace(term,'(TKVoice.Cycle>0 and .5-.5*math.cos(2*math.pi*(time-comp.RenderStart-TKVoice.Delay)*TKVoice.Tempo/math.max(1,TKVoice.Cycle*TKVoice.Rate)) or '+term+')')
        return g
    g.num('Curve','緩急　0標準 1弾む 2行き過ぎ 3弾性',0,0,3,True)
    ease='local function ease(x) x=sat(x) local e=TKVoice.Curve if e==1 then return 1-math.abs(math.cos(8*x))*(1-x)^2 elseif e==2 then return 1+(x-1)^2*(2.7*x-1) elseif e==3 then return 1-math.cos(14*x)*(1-x)^3 end return x*x*(3-2*x) end'
    for op in g.nodes:
        g.nodes[op]=g.nodes[op].replace('local function ease(x) x=sat(x) return x*x*(3-2*x) end',ease).replace('local phase=sat((u-a*.41)/.28)','local phase=TKVoice.Curve==0 and sat((u-a*.41)/.28) or ease((u-a*.41)/.28)')
    if name=='奥から手前へ':
        g.num('Defocus','奥のぼけ',0,0,18)
        g.fx('Focus','Blur',XBlurSize=lua(clock,'V.Defocus*(1-smooth(t/.32))'))
    if name=='一字ずつ':
        g.num('Dialogue','会話窓',0,0,1,True);g.text('Cursor','送り記号','▼')
        end=g.end;g.end='MixBase'
        for i,(w,h,col) in enumerate([(.894,.478,'InkEcho'),(.887,.466,'InkBase')]):
            g.rect('Dialog'+str(i),'.5+TKVoice.OffsetX','.5+TKVoice.OffsetY',f'TKVoice.Vertical>0 and {h*.56} or {w}',f'TKVoice.Vertical>0 and {w} or {h}',col,'TKVoice.Dialogue',CornerRadius=.045)
        g.set('MixEcho',Background=link(g.end));g.end=end
        g.mix(g.label('Prompt','Text(TKPen.Cursor.Value)',.019,lua(clock,pt('V.OffsetX+(v and .59 or .914)','V.OffsetY+(v and .09 or .30)+.006*sin(t*23)')),'InkEcho'),lua(clock,'V.Dialogue*smooth((t-.45)*9)'))
    if name=='扇開き':
        g.num('Arc','開き角（0で従来の動き）',0,0,360)
        for i in range(1,13):
            op='Letter'+str(i)
            center=g.get(op,'Center').replace(' if v and #ch==3 and string.find',' if TKVoice.Arc>0 then local theta=math.rad(TKVoice.Arc)*(i-1)/math.max(1,n-1+TKVoice.Arc/360)*ease(u/.34) local z=352*TKVoice.SpaceRatio x=960+z*math.sin(theta) y=540-z*math.cos(theta) end if v and #ch==3 and string.find',1)
            g.set(op,Center=center,Size=g.get(op,'Size').replace('return math.max(.0001,em','if TKVoice.Arc>0 then em=math.min(em,math.max(29,math.rad(TKVoice.Arc)*272/math.max(1,n))) end return math.max(.0001,em'))
    if name=='追い色':
        g.num('Wipe','字内連続ワイプ',0,0,1,True);g.num('Rim','縁色も入れ替え',0,0,1,True)
        for i in range(1,13):
            op='Letter'+str(i)
            for k in ['Red1','Green1','Blue1']:g.set(op,**{k:g.get(op,k).replace('local w=mode==2','local w=TKVoice.Wipe==0 and mode==2')})
            g.set(op,**outline(['TKPen.'+k+'+TKVoice.'+k+'-'+op+'.'+k for k in ['Red1','Green1','Blue1']],.036,2,'TKVoice.Rim'))
            g.nodes['Fill'+op]=g.nodes[op]
            g.set('Fill'+op,**channels('TKVoice'),**channels('TKPen','2'))
            pre=clock+strings+f"local n=math.min(12,#chars(TKPen.Original.Value)) local j=V.Backwards>0 and n-{i} or {i-1} local a=sat((t-.035)*n/.78-j) local b=(V.Backwards>0 and -1 or 1)*(a-1)*.5 local p={op}.Size "
            mask=g.mask('Sweep'+str(i),.5,.5,lua(pre,'v and p*1.6 or p*a*1.15'),lua(pre,'v and p*a*2.1 or p*2.6'))
            g.set(mask,Center=lua(pre,pt(op+'.Center.X+(v and 0 or b*p*1.15)',op+'.Center.Y-(v and b*p*2.1 or 0)')))
            g.mix('Fill'+op,'TKVoice.Wipe*MixLetter'+str(i)+'.Blend',mask)
    return g
