from screens import *
def effect(key):
    g=Graph(light=True)
    g.cat='Transitions' if key=='Z11' else 'Effects'
    g.controls=[x for x in g.controls if any('Source = "'+k+'"' in x for k in ['Reduce','Motion','Tempo','Delay'])]
    g.nodes={k:g.nodes[k] for k in ['TKVoice']}
    g.end=g.add('InA','Transform',Size=1)
    g.show('InA','Input',slot='MainInput1')
    if key=='Y02':
        g.num('Beat','音量（Fairlight／曲線）',0)
        g.num('AutoBeat','BPMで駆動',1,0,1,True);g.num('BPM','テンポ',120,30,300);g.num('Rate','フレームレート',24,1,120)
        g.num('Zoom','拡大',.052,0,.32);g.num('GainPulse','明るさ',.18,0,1);g.num('Shake','横揺れ',.003,0,.04)
        p=clock+'local z=m*(V.AutoBeat>0 and math.exp(-6*((f*V.BPM/V.Rate/60)%1)) or V.Beat) '
        g.set('InA',Size=lua(p,'1+z*V.Zoom'),Center=lua(p,pt('.5+z*V.Shake*sin(f*.4)','.5')))
        g.fx('Pulse','BrightnessContrast',Gain=lua(p,'1+z*V.GainPulse'))
    if key=='Z02':
        g.num('Texture','質感　0かすれ 1スプレー 2紙 3手描き線',2,0,3,True)
        g.num('Strength','濃さ',.34);g.num('ScaleNoise','粒度',23,1,100)
        g.add('Fibre','FastNoise',**shape,Detail=6,Contrast=3,LockXY=0,XScale='TKVoice.ScaleNoise',YScale='TKVoice.Texture==3 and 150 or TKVoice.ScaleNoise',Seethe=lua(clock,'math.floor(f/5)*.015*m'))
        a='if(n1<.5,if(r2<.33,1,0),if(n1<1.5,if(r2>.75,1,0),if(n1<2.5,(1-r2)*.56,if(abs(r2-.5)<.065,1,0))))'
        g.pixel('Paper',[c+'*(1-n2*'+a+')' for c in ['r1','g1','b1']]+['a1*(1-if(n1<1.5,n2*'+a+',0))'],['TKVoice.Texture','TKVoice.Strength'],'Fibre')
    if key=='Z11':
        g.num('Transition','切替　0押出 1ズーム 2ぼかし 3乱れ',0,0,3,True)
        g.show('InB','Input',slot='MainInput2')
        p=clock+'local a=V.Transition local z=smooth(t) local b=sin(t*pi) local d=(a==3 and sin(math.floor(f/2)*27)*.084*b*m or 0) '
        for i,n in enumerate(['InA','InB']):
            if i:g.add(n,'Transform')
            g.set(n,Center=lua(p,pt(f'.5+(a==0 and {i}-z or d)','.5')),Size=lua(p,'a==1 and 1+'+('1-z' if i else 'z')+' or 1'))
        g.end='InA'
        g.mix('InB',lua(p,'(a==0 or t>=.5) and 1 or 0'))
        g.fx('CutBlur','Blur',XBlurSize=lua(p,'a==2 and b^3*22 or 0'))
        g.pixel('Lines',[c+'*(1-n1*(.12+.12*sin(860*y)))' for c in ['r1','g1','b1']]+['a1'],[lua(p,'a==3 and b or 0')])
    return g
def backdrop(key):
    g=Graph(light=True)
    g.hide('Original')
    if key=='Y01':
        g.num('Display','表示　0バー 1円形 2波形',0,0,2,True)
        g.num('PreviewBeat','デモの動き',1,0,1,True);g.num('Level','振幅',.36,.02,.75)
        for i in range(16):
            g.num('Band'+str(i+1),f'帯域 {i+1:02}（低 → 高）',.12)
            g.set('TKVoice',**{'Wave'+str(i+1):0})
            g.user('TKVoice','Wave'+str(i+1),'波形'+str(i+1),'LINKID_DataType = "Number", INPID_InputControl = "SliderControl", INP_Default = 0, INP_MinAllowed = -1, INP_MaxAllowed = 1')
            p=clock+f'local k={i} local d=V.Display local a=k*pi/8 local r=V.PreviewBeat>0 and .44+.31*sin(k*1.12+f/7)+.21*cos(k*.93-f/4) or V.Band{i+1} local h=.006+V.Level*sat(r)*V.MainScale local w=V.PreviewBeat>0 and sin(f*.32+k*.78)*r or V.Wave{i+1} '
            name='Meter'+str(i)
            col=[f'{c}*{1-i/15}+{v}*{i/15}' for c,v in zip(rgb('TKPen'),rgb('InkEcho'))]
            g.rect(name,.5,.5,lua(p,'d==1 and .012 or d==2 and .039 or .031'),lua(p,'d==2 and .012 or d==1 and h*.57 or h'),col,1,Angle=lua(p,'d==1 and -k*22.5 or 0'),CornerRadius=.25)
            g.set(name+'Mask',Center=lua(p,pt('.5+V.OffsetX+(d==1 and sin(a)*(.143+h*.285)*.5625 or (k-7.5)*.04)','V.OffsetY+(d==1 and .5+cos(a)*(.143+h*.285) or d==2 and .5+w*V.Level or .25+h*.5)')))
    return g

