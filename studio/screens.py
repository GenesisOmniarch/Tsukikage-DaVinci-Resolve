from motions import *
def linegraph(key):
    g=Graph()
    g.hide('LineStarts');g.set('MixEcho',Blend=0)
    if key=='I02':
        g.hide('Original')
        g.show('TKPen','StyledText','字幕テキスト')
        g.controls.insert(0,g.controls.pop())
        g.set('TKPen',StyledText='=今日、君を待った。')
        for k in g.nodes:g.nodes[k]=g.nodes[k].replace('TKPen.Original.Value','TKPen.StyledText.Value')
        g.default('OffsetY',-.32,'TKVoice')
        return g
    g.default('Original','夜を\n越えて\n君のもとへ')
    g.default('Reading','よるを\nこえて\nきみのもとへ')
    g.text('LineStarts','句・行の開始（F）')
    for k in g.nodes:
        if k not in ['TKPen','TKVoice']:
            for fld in ['Original','Reading','Rubies']:
                g.nodes[k]=g.nodes[k].replace('TKPen.'+fld+'.Value','Live'+fld+'.StyledText.Value')
    for fld in ['Original','Reading','Rubies']:
        g.label('Live'+fld,lua(rows,'Text(split(TKPen.'+fld+".Value)[j] or '')"),.01,pt(.5,.5))
    if key=='N01':
        g.default('MainScale',1.48,'TKVoice');g.default('SpaceRatio',1.43,'TKVoice')
        g.fx('Punch','Transform',Size=lua(rows,"math.min(1.65,math.max(.67,(v and 3.2 or 5.9)/math.max(1,#chars(s))))*(1+.19*m*(1-smooth(u*5)))"),Center=lua(rows,pt('v and .465 or .5','v and .5 or .47')))
    if key=='K04':
        g.text('Title','曲名','夜の向こう');g.num('Player','プレイヤー表示',1,0,1,True)
        g.default('MainScale',.80,'TKVoice');g.default('SpaceRatio',.72,'TKVoice')
        g.default('Transparent',0,'TKVoice')
        pre=rows+"local z=(1-smooth(u*5))*m*(j>1 and 1 or 0) "
        g.fx('Scroll','Transform',Center=lua(pre,pt('v and .5-z*.148 or .5','v and .5 or .5-z*.163')))
        for i in [-3,-2,-1,1,2,3]:
            p=pre+f"local r={i} local a=L[j+r] or '' local d=r+z "
            name='Row'+str(i+4)
            g.mix(g.label(name,lua(p,'Text(vt(a))'),lua(p,"math.min(.034,(v and .29 or .64)/math.max(1,#chars(a)))"),lua(p,pt("V.OffsetX+(v and .534-d*.148 or .5)","V.OffsetY+(v and .5 or .537-d*.163)")),'InkEcho'),lua(p,'sat((2.48-math.abs(d))*.46)'))
        g.mix(g.label('TrackTitle','Text(TKPen.Title.Value)',.024,pt(.5,.913),'InkEcho'),'TKVoice.Player')
        g.rect('Rail',.5,.088,.62,.004,'InkEcho','TKVoice.Player*.24')
        g.rect('Elapsed',.5,.088,lua(clock,'.62*t'),.006,'InkEcho','TKVoice.Player')
        g.set('ElapsedMask',Center=lua(clock,pt('.19+.31*t','.088')))
        g.rect('Playhead',.5,.088,.009,.016,'TKPen','TKVoice.Player','EllipseMask')
        g.set('PlayheadMask',Center=lua(clock,pt('.19+.62*t','.088')))
    if key=='N12':
        g.num('Melt','溶ける幅',9,2,22)
        pre=rows+'local a=j<n and smooth((u-.62)/.38) or 0 '
        g.set('MixEcho',Background=link('EmptyBase'))
        old=g.end
        new=g.label('Following',lua(rows,"Text(vt(L[j+1] or ''))"),lua(rows,"math.min(.07,(v and .35 or .68)/math.max(1,#chars(L[j+1] or '')))"),lua(rows,pt('V.OffsetX+(v and .534 or .5)','V.OffsetY+(v and .5 or .537)')))
        g.end=g.add('Liquefy','Dissolve',Background=link(old),Foreground=link(new),Mix=lua(pre,'a'))
        g.fx('Smear','Blur',XBlurSize=lua(pre,'V.Melt*sin(a*pi)'))
        g.pixel('InkThreshold',[c+'*(1-n1)+n1*'+k+'*min(1,max(0,(a1-.105)*12))' for c,k in zip(['r1','g1','b1','a1'],['n2','n3','n4','1'])],[lua(pre,'sin(pi*a)')]+rgb('TKPen'))
        g.mix(g.end,back='MixBase',name='MeltResult')
    return g
def screen(key):
    if key in ('I02','K04','N01','N12'):return linegraph(key)
    g=Graph(light=True)
    g.default('Reading','よるをほどいて')
    if key in ('O02','N10','K11'):
        g.text('LineStarts','行の開始（F）')
        g.default('Original','今、どこ？\n駅のそば\n月が出てる\n会いに行くよ')
    if key=='O02':
        g.palette('InkBubble','相手の吹き出し',(.12,.22,.35))
        g.palette('ReplyText','自分の文字色',WHITE)
        g.palette('ChatEdge','文字の縁',(.035,.052,.105))
        g.rename_color('TKPen','相手の文字色')
        g.rename_color('InkEcho','自分の吹き出し')
        for i in range(5):
            p=rows+f"local k=j-{i} local a=L[k] or '' local side=k%2==0 and 1 or -1 local z=(1-smooth(u*5))*m local d={i}-z local w=math.min(.56,.085+.032*#chars(a)) local x=v and .22+d*.162 or .5+side*(.365-w/2) local y=v and .5-side*(.345-w*.53) or .215+d*.182 "
            vis=lua(p,"a~='' and sat(4-d)*sat(1+d) or 0")
            name='Bubble'+str(i)
            col=[lua(p,'side==1 and '+c+' or '+b) for c,b in zip(rgb('InkEcho'),rgb('InkBubble'))]
            g.rect(name,.5,.5,lua(p,'v and .104 or w'),lua(p,'v and w*1.06 or .133'),col,vis,CornerRadius=.28)
            g.set(name+'Mask',Center=lua(p,pt('x','y')))
            g.mix(g.label('Message'+str(i),lua(p,'Text(vt(a))'),lua(p,'V.MainScale*math.min(v and .023 or .034,(v and .269 or .484)/math.max(1,#chars(a)))'),lua(p,pt('x','y')),[lua(p,'side==1 and '+c+' or '+b) for c,b in zip(rgb('ReplyText'),rgb('TKPen'))],**outline('ChatEdge',.064)),vis)
    if key=='N10':
        for i in range(-2,3):
            p=rows+f"local k=j+({i}) local a=L[k] or '' local z=smooth((u-.52)/.48)*(j<n and 1 or 0) local h=(k-j-z) local phi=(j+z)*2.4 local r=cos(k*2.4)-cos(j*2.4)*(1-z)-cos((j+1)*2.4)*z local x=.5+(v and r*.25 or .69*h) local y=.5+(v and -.82*h or r*.34) "
            g.mix(g.label('Word'+str(i+3),lua(p,'Text(vt(a))'),lua(p,'V.MainScale*math.min(.11,(v and .41 or .72)/math.max(1,#chars(a)))/(1+math.abs(h)*1.4)'),lua(p,pt('x','y')),AngleZ=lua(p,'r*32*m')),lua(p,'sat(1-math.abs(h)*.64)'))
    if key=='K11':
        g.num('BPM','テンポ',120,30,300);g.num('Rate','フレームレート',24,1,120);g.num('Count','予告の拍数',4,1,12,True)
        g.text('Ends','行の終了（F）','');g.default('LineStarts','72 168 264 360')
        p=rows+"local e=nums(TKPen.Ends.Value) local a=0 for k=1,#T-1 do if T[k]>f and (k==1 or f>=(e[k-1] or T[k]-V.Count*60*V.Rate/V.BPM)) then a=T[k]-f break end end local b=math.ceil(a*V.BPM/(60*V.Rate)) "
        g.mix(g.label('Cue',lua(p,"Text(vt(b>V.Count and '間奏 '..math.ceil(a/V.Rate) or string.rep('● ',b)..string.rep('○ ',V.Count-b)))"),'TKVoice.MainScale*.043',pt('.5+TKVoice.OffsetX','.5+TKVoice.OffsetY'),'TKPen'),lua(p,'a>0 and 1 or 0'))
    if key=='K08':
        g.text('Notes','開始F 尺F MIDI番号（1音1行）','0 18 60\n20 25 64\n45 12 62\n60 38 67\n100 45 65')
        g.num('Window','表示区間（F）',135,30,600);g.num('BasePitch','中央のノート',64,0,127,True)
        for i in range(-2,3):
            g.rect('GuideLine'+str(i+2),.5,.5+i*.092,.86,.0016,'TKPen',.19 if i==0 else .10)
        g.rect('PitchNow',.25,.5,.00165,.476,'TKPen',.65)
        g.rect('PitchHead',.25,.738,.006,.0107,'TKPen',.92,kind='EllipseMask')
        for i in range(24):
            p=clock+strings+f"local a=nums(TKPen.Notes.Value) local w=V.Window local j=1 while a[j] and (a[j]+(a[j+1] or 0))<f-w*.22 do j=j+3 end j=j+{3*i} local d=(a[j] or 0)-f local l=a[j+1] or 0 local h=a[j+2] or V.BasePitch "
            n='Pitch'+str(i);g.rect(n,.5,.5,lua(p,'math.max(.00001,l/V.Window*.94)'),lua(p,'d<=0 and d+l>0 and .025 or .0185'),'InkEcho',lua(p,'l>0 and (d<=0 and d+l>0 and 1 or d+l<=0 and .38 or .76) or 0'),CornerRadius=.45)
            g.set(n+'Mask',Center=lua(p,pt('.25+(d+l*.5)/w','.5+(h-V.BasePitch)*.023')))
    if key=='O08':
        g.default('Original','歌唱　Ａ\n作詞　Ｂ\n作曲　Ｃ\n映像　Ｄ')
        g.num('Roll','ロール',1,0,1,True);g.num('Panels','終了画面の枠',0,0,1,True)
        for x,n in [(.264,'Left'),(.736,'Right')]:g.rect(n,x,.49,.414,.414,'InkEcho','TKVoice.Panels',Solid=0,BorderWidth=.0015)
        p=clock+strings+"local a=split(TKPen.Original.Value) local d=V.Roll*(t-.5)*(1.3+#a*.09) "
        g.mix(g.label('Roll',lua(p,'Text(TKPen.Original.Value)'),.037,pt(.5,.5),LineSpacing=1.45),lua(p,'v and 0 or 1'))
        g.set('Roll',Center=lua(p,pt('.5+V.OffsetX','.5+V.OffsetY+d')))
        for i in range(12):
            a=p+f"local k={i+1} "
            g.mix(g.label('Credit'+str(i),lua(a,"Text(vt(a[k] or ''))"),.034,lua(a,pt('.5+(#a*.5+.5-k)*.077+d','.5'))),'TKVoice.Vertical')
    return g
def ime():
    g=Graph();g.text('Candidates','変換候補','月を解いて　月をほどいて')
    p=clock+strings+"local a=chars(TKPen.Reading.Value) local n=math.floor(sat(t/.45)*#a) "
    for i in range(1,13):
        g.set('MixLetter'+str(i),Blend=lua(clock,'t>=.74 and 1 or 0'))
    g.mix(g.label('Typed',lua(p,"Text(vt(table.concat(a,'',1,n)))"),.05,lua(p,pt('v and .534 or .5','v and .5 or .537'))),lua(p,'t<.74 and 1 or 0'))
    g.rect('Underline',.5,.5,lua(p,'v and .001 or n*.051'),lua(p,'v and n*.091 or .003'),'InkEcho',lua(p,'t<.74 and 1 or 0'))
    g.set('UnderlineMask',Center=lua(p,pt('v and .57 or .5','v and .5 or .478')))
    g.rect('CandidateBox',.5,.31,.58,.128,'InkBase',lua(p,'t>.46 and t<.74 and .97 or 0'),CornerRadius=.08)
    g.set('CandidateBoxMask',Center=lua(p,pt('v and .295 or .5','v and .5 or .31')),Width=lua(p,'v and .35 or .58'))
    g.mix(g.label('Choices','Text(TKPen.Candidates.Value)',lua(p,"math.min(.03,(v and .30 or .53)/math.max(1,#chars(TKPen.Candidates.Value)))"),lua(p,pt('v and .295 or .5','v and .5 or .31')),'InkEcho'),lua(p,'t>.46 and t<.74 and 1 or 0'))
    return g

