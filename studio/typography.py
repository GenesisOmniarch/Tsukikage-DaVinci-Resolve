from native import *

def tracking():
    g=extend('追い色')
    g.num('Words','語の強調　0従来 1累積 2現在のみ',0,0,2,True)
    g.text('Cuts','語頭の文字番号（1 3 5）','1 3 5',1)
    g.text('Cues','語の開始F（空欄で等分）','',1)
    g.num('AudioLift','音量による拡大幅',0,0,.42)
    g.num('LevelIn','音量（手動・キーフレーム）',0)
    g.num('LevelMode','音量入力　0手動 1記録済み',0,0,1,True)
    g.num('Beat','記録済みの音量',0)
    words="""local V=TKVoice local pos=V.Backwards>0 and n-i+1 or i local a={1} local m=pos local total=math.max(1,n) if V.Words>0 then for x in TKPen.Cuts.Value:gmatch('%d+') do x=tonumber(x) if x>a[#a] and x<=n then a[#a+1]=x end end m=1 for j,k in ipairs(a) do if i>=k then m=j end end total=#a if V.Backwards>0 then m=total-m+1 end end local f=(time-comp.RenderStart-V.Delay)*V.Tempo local frames=math.max(1,comp.RenderEnd-comp.RenderStart+1) local now=0 local c={} if V.Words>0 then for x in TKPen.Cues.Value:gmatch('%d+') do c[#c+1]=tonumber(x) end end for j=1,total do if f>=(c[j] or (j-1)*frames/total) then now=j end end """
    for i in range(1,13):
        op='Letter'+str(i)
        for k in ['Red1','Green1','Blue1']:
            s=g.get(op,k).replace(' return TKPen.'," if TKVoice.Words>0 then "+words+"w=(m==now or (V.Words==1 and m<=now)) and 1 or 0 end return TKPen.")
            g.set(op,**{k:s})
        size=g.get(op,'Size').replace('return math.max(.0001,em','if TKVoice.AudioLift>0 then '+words+' if m==now then local level=V.LevelMode>0 and V.Beat or V.LevelIn em=em*(1+V.AudioLift*sat(level)) end end return math.max(.0001,em')
        g.set(op,Size=size);g.set('Fill'+op,Size=op+'.Size')
        g.set('OverFill'+op,Blend='TKVoice.Words==0 and TKVoice.Wipe*Mix'+op+'.Blend or 0')
    return g

def polished():
    g=motion('N04')
    g.num('Finish','材質　0光の帯 1クローム 2ガラス',0,0,2,True)
    g.num('Glass','ガラスの透明度',.69,0,.92)
    g.num('Gleam','縁の反射',.78,0,1)
    for i in range(1,13):
        g.set('Letter'+str(i),**outline('TKPen',.047,2,'TKVoice.Finish>0 and 1 or 0'))
    # Add surface shading to glyphs only, then reapply untouched ruby and kana.
    g.end='MixLetter12'
    g.fx('Bevel','Blur',XBlurSize=2.65)
    g.end='MixLetter12'
    args=['TKVoice.Finish','TKVoice.Glass','TKVoice.Gleam',lua(clock,'m*t')]+rgb('InkEcho')
    inter=['min(1,abs(1-a2)*2.15)','abs(y-.54+.014*sin(17*x+6*n4))','max(0,1-abs(x+y*.17-1.45*n4+.14)*14)','max(0,1-abs(y-.543+.014*sin(17*x+6*n4))*195)']
    forms=[]
    for c,h in zip(['r1','g1','b1'],['n5','n6','n7']):
        metal=f'{c}*min(1,.068+.72*min(1,i2*23)+.85*i4)+a1*{h}*(.32*i3+.53*i1*n3)'
        glass=f'{c}*(1-n2)+a1*{h}*(i3*.35+i1*n3)'
        forms.append(f'min(a1,if(n1<1.5,{metal},{glass}))')
    forms.append('a1*if(n1<1.5,1,min(1,1-n2+i1*n3+i3*.35))')
    layer(g,'Cast',forms,args,inter,'Bevel')
    g.end=g.add('Surface','Dissolve',Background=link('MixLetter12'),Foreground=link('Cast'),Mix='TKVoice.Finish>0 and 1 or 0')
    g.set('MixRuby1',Background=link('Surface'))
    g.set('Polish',Blend='TKVoice.Finish==0 and 1 or 0')
    g.end='FinalType'
    return g

def droplets():
    g=screen('N12')
    g.num('Drips','下へ垂らす長さ',0,0,.34)
    g.num('Streaks','しずくの細かさ',48,14,130,True)
    g.end='MixLetter12'
    # Stretch downward from the bodies of the letters, keeping the original strokes.
    p=rows+'local d=m*V.Drips*smooth((u-.09)*1.91) '
    inter=['max(0,1-abs(x*n2-floor(x*n2)-.5)*4.8)*(.19+.81*abs(sin(floor(x*n2)*137.5)))']
    forms=[f'max({k}1,get{k}1b(x,y+i1*n1*max(0,min(1,(.552+n3-y)/(.067+n1*i1))))*.96)' for k in 'rgba']
    layer(g,'Downpour',forms,[lua(p,'d'),'TKVoice.Streaks','TKVoice.OffsetY'],inter)
    g.set('MixRuby1',Background=link('Downpour'))
    g.end='MeltResult'
    return g

def behind():
    g=motion('Z10')
    tint(g,'InkBase',(.89,.876,.806));g.default('Font','Yu Gothic');g.default('Style','Bold')
    g.num('Behind','前景を避けて文字を表示',0,0,1,True)
    g.num('SubjectX','前景の中心 X',.5,0,1)
    g.num('SubjectY','前景の中心 Y',.5,0,1)
    g.num('SubjectSize','前景の大きさ',1,.08,3)
    g.num('Feather','境界の柔らかさ',.002,0,.05)
    g.add('Contour','PolylineMask',MaskWidth=1920,MaskHeight=1080,Solid=1,SoftEdge='TKVoice.Feather',Center=pt('TKVoice.SubjectX','TKVoice.SubjectY'),Size='TKVoice.SubjectSize')
    half=[(0,.325),(.039,.314),(.071,.278),(.086,.217),(.091,.132),(.082,.049),(.064,-.006),(.049,-.043),(.05,-.092),(.079,-.125),(.143,-.172),(.18,-.214),(.208,-.326),(.23,-.59)]
    points=half+[(-x,y) for x,y in reversed(half[1:])]
    path=', '.join('{ Linear = true, X = %s, Y = %s }'%(x,y) for x,y in points)
    g.nodes['Contour']=g.nodes['Contour'].replace('Inputs = {','Inputs = {\n          Polyline = Input { Value = Polyline { Closed = true, Points = { '+path+' } }, },',1)
    g.show('Contour','Polyline','前景の輪郭（Fusion）')
    # Punch the pre-multiplied type with the foreground alpha. The layer below remains visible.
    g.add('Subject','Background',**shape,EffectMask=link('Contour','Mask'),TopLeftAlpha=1)
    g.end='MixReading'
    g.pixel('Occlude',[c+'*(1-a2)' for c in ['r1','g1','b1','a1']],second='Subject')
    g.end=g.add('Stencil','Dissolve',Background=link('Matte'),Foreground=link('Occlude'),Mix='TKVoice.Behind')
    return g

def near():
    g=Graph()
    g.num('Scan','自動で走査',1,0,1,True)
    g.num('PX','反応点 X',.5,0,1);g.num('PY','反応点 Y',.5,0,1)
    g.num('Radius','反応半径',.21,.025,1)
    g.num('Lift','持ち上げ',.035,-.12,.12);g.num('Enlarge','拡大率',.27,0,1)
    g.palette('Touch','近接色',(.97,.53,.22))
    for i in range(1,13):
        op='Letter'+str(i)
        p=clock+strings+f"""local i={i} local a={{}} for c in TKPen.Original.Value:gmatch(pat) do if not(v and #a>0 and c:match('[a-zA-Z0-9]') and a[#a]:match('^[a-zA-Z0-9]+$')) then a[#a+1]=c end end local n=math.min(12,#a) local d=(i-(n+1)*.5)*math.min(v and 149 or 180,(v and 800 or 1480)/math.max(1,n))*V.SpaceRatio local x=V.OffsetX+(v and 1026 or 960+d)/1920 local y=1+V.OffsetY-(v and 540+d or 500)/1080 local px,py=V.PX,V.PY if V.Scan>0 then px=V.OffsetX+(v and .534 or -.08+1.16*t) py=V.OffsetY+(v and 1.08-t*1.16 or .537) end local w=smooth(1-math.sqrt((x-px)^2+((y-py)*.5625)^2)/V.Radius)*m """
        g.set(op,Center=g.get(op,'Center').replace('return Point(x/1920','do local lift=0 do '+p+'lift=V.Lift*w*(V.ShowRuby>0 and .12 or 1) end if v then x=x+1080*lift else y=y-1080*lift end end return Point(x/1920'),
            Size=g.get(op,'Size').replace('return math.max(.0001,em',p+'return math.max(.0001,em*(1+w*V.Enlarge*(V.ShowRuby>0 and .36 or 1))'),
            **channels([lua(p,'(1-sat(w))*'+x+'+sat(w)*'+y) for x,y in zip(rgb('TKPen'),rgb('Touch'))]))
    return g

def gloss():
    g=Graph()
    g.text('Aside','割注（改行で2行）','しずかな\nあおい')
    g.num('After','何文字目の後',2,0,12,True);g.num('Inset','割注の幅（字）',2,1,4)
    g.default('Original','夜の月を待つ');g.default('Reading','よるのつきをまつ')
    g.default('MainScale',.82,'TKVoice');g.default('SpaceRatio',.86,'TKVoice')
    g.hide('LineStarts');g.set('MixEcho',Blend=0)
    for i in range(1,13):
        op='Letter'+str(i)
        g.set(op,Center=g.get(op,'Center').replace('local d=0','h=h+(i>math.min(n,TKVoice.After) and .5 or -.5)*TKVoice.Inset*p*TKVoice.SpaceRatio local d=0'))
    for j in range(2):
        p=clock+strings+f"""local n=math.min(12,#chars(TKPen.Original.Value)) local w=math.min(v and 149 or 180,(v and 800 or 1480)/math.max(1,n))*V.SpaceRatio local s=split(TKPen.Aside.Value)[{j+1}] or '' local size=math.min(.367*w*V.MainScale,.86*w*V.Inset/math.max(1,#chars(s))) local h=(math.min(n,V.After)-n*.5)*w local d={j-.5}*size*1.16 """
        g.mix(g.label('AsideRow'+str(j),lua(p,'Text(vt(s))'),lua(p,'size/1920'),lua(p,pt('V.OffsetX+(v and 1026-d or 960+h)/1920','1+V.OffsetY-(v and 540+h or 500+d)/1080')),'InkEcho'),lua(p,'smooth(t/.105)*smooth((1-t)/.075)'))
    return g

def board():
    g=Graph()
    g.num('Pitch','横のドット数',244,108,460,True)
    g.num('ScrollLED','スクロール',1,0,1,True)
    g.num('Lamp','残光の強さ',.28)
    g.default('Transparent',0,'TKVoice')
    g.default('Font','Yu Gothic');g.default('Style','Bold')
    tint(g,'TKPen',(1,.679,.225));tint(g,'InkBase',(.024,.033,.05))
    g.set('MixEcho',Background=link('EmptyBase'))
    p=clock+'local a=(.5-t)*1.58*m*V.ScrollLED '
    g.end='MixLetter12'
    inter=['(floor(x*n1)+.5)/n1','(floor(y*n1*.5625)+.5)/(n1*.5625)','x*n1-floor(x*n1)-.5','y*n1*.5625-floor(y*n1*.5625)-.5']
    forms=[f'get{k}1b(i1,i2)*min(1,max(0,(.212-i3*i3-i4*i4)*20))' for k in 'rgba']
    layer(g,'Screen',forms,['TKVoice.Pitch'],inter)
    g.fx('Afterlight','Glow',Glow=.51,XGlowSize=4,Blend='TKVoice.Lamp')
    g.mix('Screen',.72)
    g.set('MixRuby1',Background=link(g.end))
    g.end='MixReading'
    g.fx('Marquee','Transform',Center=lua(p,pt('.5+(v and 0 or a)','.5-(v and a or 0)')))
    g.mix(g.end,back='MixBase',name='Sign')
    return g

def poster():
    g=screen('K04')
    tint(g,'InkBase',(.044,.073,.123));tint(g,'InkEcho',(.64,.826,.913))
    g.num('Poster','全文ポスター（静止）',0,0,1,True)
    g.num('Cols','段数',2,1,4,True)
    g.num('Tracking','ポスター文字倍率',1,.4,1.35)
    rolling=g.end;g.end='MixBase'
    decor(g,'RuleTop',.5,.845,.82,.0018,'InkEcho',.78)
    decor(g,'RuleBottom',.5,.105,.82,.0018,'InkEcho',.78)
    g.mix(g.label('Heading','Text(TKPen.Title.Value)',.031,pt(.5,.911),'InkEcho'))
    for k in range(4):
        p=clock+strings+f"""local A=split(TKPen.Original.Value) local r=math.ceil(#A/V.Cols) local k={k} local a={{}} local n=1 for i=1,#A do n=math.max(n,#chars(A[i])) end for i=k*r+1,math.min(#A,(k+1)*r) do a[#a+1]=A[i] end local x=(k+.5)/V.Cols-.5 local sz=math.min(.032,.285/r,.77/(n*V.Cols))*V.Tracking """
        g.mix(g.label('Verse'+str(k),lua(p,'Text(table.concat(a,nl))'),lua(p,'sz'),lua(p,pt('.5+x*.83+V.OffsetX','.48+V.OffsetY'))),lua(p,'not v and k<V.Cols and 1 or 0'))
    # Text+ accepts one vertical run per label, arranged right to left in tiers.
    for k in range(40):
        p=clock+strings+f"""local A=split(TKPen.Original.Value) local k={k} local r=math.ceil(#A/V.Cols) local n=1 for i=1,#A do n=math.max(n,#chars(A[i])) end local sz=math.min(.032,.56/r,.29/(n*V.Cols))*V.Tracking local x=((k%r)+.5)/r-.5 local y=(math.floor(k/r)+.5)/V.Cols-.5 """
        g.mix(g.label('Column'+str(k),lua(p,"Text(vt(A[k+1] or ''))"),lua(p,'sz'),lua(p,pt('.5-x*.79+V.OffsetX','.48-y*.67+V.OffsetY'))),lua(p,'v and k<#A and 1 or 0'))
    g.end=g.add('Sheet','Dissolve',Background=link(rolling),Foreground=link(g.end),Mix='TKVoice.Poster')
    return g
