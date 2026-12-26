from extend import *
def timing(g):
    g.text('MoraStarts','モーラの開始（F）')
    g.text('Parents','対応する親字番号')
sync=clock+strings+"""local L=chars(TKPen.Original.Value) local n=math.min(12,#L) local A=nums(TKPen.MoraStarts.Value) local P=nums(TKPen.Parents.Value) local function at(i) if #A==0 then return len*(i-1)/math.max(n,1) end for j,x in ipairs(A) do if (P[j] or j)>=i then return x end end return len end """
def motion(key):
    g=Graph()
    if key in ('K10','N08','N02'):timing(g)
    if key=='K10':
        g.text('Ball','目印　● ♪ ★','●')
        pre=sync+"""local i=1 for k=1,n do if at(k)<=f then i=k end end local z=sat((f-at(i))/math.max(1,at(i+1)-at(i))) local hop=4*z*(1-z)*m local p=math.min(v and 149 or 180,(v and 800 or 1480)/math.max(1,n))*V.SpaceRatio local h=(math.min(i+z,n)-(n+1)/2)*p local d=115+65*hop+V.ShowRuby*52 """
        g.mix(g.label('Bounce','Text(TKPen.Ball.Value)',.033,lua(pre,pt('V.OffsetX+(v and 1026+d or 960+h)/1920','1+V.OffsetY-(v and 540+h or 500-d)/1080')),'InkEcho',Font='TKVoice.Font'),lua(pre,'n>0 and f>=at(1) and 1 or 0'))
    if key=='N02':g.text('Actions','字ごとの動き　揺 落 割（空白区切り）','揺 揺 落 落 割 割')
    if key=='N08':g.num('Seed','散開の種',23,1,999,True);g.num('Trail','輪郭の残像',.52)
    if key=='N09':g.num('Step','揺れの間隔（F）',4,2,24,True)
    if key=='N07':g.num('CurveHeight','曲線の高さ',.14,0,.28)
    if key=='Z01':
        g.palette('InkPaper','紙片の色',WHITE)
        g.palette('PaperEdge','文字の縁',BLACK)
    if key in ('N02','N07','N08','N09','O04','Z01'):
        previous='MixEcho'
        for i in range(1,13):
            op='Letter'+str(i);mix='Mix'+op
            pre=clock+f'local k={i} '
            def shift(body):g.set(op,Center=g.get(op,'Center').replace('return Point(x/1920',body+' return Point(x/1920'))
            if key=='O04':
                scramble=" local b={} for c in ('アイウエオカキクケコサシスセソツキホシヲユメ'):gmatch(pat) do b[#b+1]=c end local t=(time-comp.RenderStart-TKVoice.Delay)*TKVoice.Tempo if ch~='' and TKVoice.Reduce==0 and t<(i+1)*3 then return Text(b[1+(i*7+math.floor(t/2)*13)%#b]) end "
                g.set(op,StyledText=g.get(op,'StyledText').replace('local function vt',scramble+'local function vt'))
            if key=='N07':
                shift("local b=(.5+(i-(n+1)*.5)*math.min(.078,.70/math.max(1,n))*TKVoice.SpaceRatio+(.5-u)*.94*TKVoice.Motion*(1-TKVoice.Reduce))%1 local z=math.sin(2*math.pi*b)*TKVoice.CurveHeight if v then x=x+z*1080 y=y-h+(b-.5)*1250 else x=x-h+(b-.5)*2250 y=y+z*1080 end")
            if key=='N09':
                p=pre+'local a=math.floor(f/V.Step)*19.41+k*71.2 '
                shift("local w=math.floor((time-comp.RenderStart-TKVoice.Delay)*speed/TKVoice.Step)*19.41+i*71.2 local z=TKVoice.Motion*(1-TKVoice.Reduce) x=x+z*5*math.sin(w) y=y+z*6*math.cos(w*4)")
                g.set(op,AngleZ=lua(p,'m*2.1*sin(a*5)'),Size=g.get(op,'Size').replace('return math.max(.0001,em',p+'return math.max(.0001,em*(1+.035*m*cos(a))'))
            if key=='Z01':
                angle=(i*17%27)-13
                g.set(op,**outline('PaperEdge',.06))
                g.set(op,Font='TKVoice.Font' if i%3==1 else 'TKPen.Font',Style='TKVoice.Style' if i%3==1 else 'TKPen.Style',AngleZ=angle)
                g.end=previous
                paper='Paper'+str(i)
                colors=[x+'*'+str(.84+.055*(i%4)) for x in rgb('InkPaper')]
                g.rect(paper,.5,.5,op+'.Size*1.14',op+'.Size*2.12',colors,lua(clock+strings,f'#chars(TKPen.Original.Value)>={i} and smooth(t*9)*smooth((1-t)*12) or 0'),Angle=angle)
                g.set(paper+'Mask',Center=op+'.Center')
                g.set(mix,Background=link(g.end));previous=mix
            if key in ('N08','N02'):
                p=sync+f'local k={i} '
                if key=='N08':
                    p+="local begin=(#A>0 and at(k) or at(k)*.32) local z=sat((f-begin)/math.max(6,math.min(22,len*.23))) local aa=1-smooth(z*2.15) local bb=1-smooth((z-.48)/.52) local seed=V.Seed*3.71+k*17.41 local x=sin(seed)*.25*aa+cos(seed*31)*.067*bb local y=cos(seed*2.7)*.38*aa+sin(seed*5.3)*.11*bb "
                    g.set(mix,Center=lua(p,pt('.5+x*m','.5+y*m')),Blend=lua(p,'(V.Reduce>0 and 1 or smooth(z*5))*smooth((1-t)*12)'))
                    g.set(op,AngleY=lua(p,'m*180*aa'),Size=g.get(op,'Size').replace('return math.max(.0001,em',p+'return math.max(.0001,em*(1+m*(.7*sin(z*pi)^8-.44*aa))'))
                    tr='Trace'+str(i)
                    g.nodes[tr]=g.nodes[op];g.set(tr,Center=op+'.Center',Enabled1=0,**outline('InkEcho',.024))
                    g.mix(tr,lua(p,'V.Trail*m*sin(z*pi)^2'),Center=lua(p,pt('.5+x*m*1.55','.5+y*m*1.55')))
                else:
                    p+="local act={} for s in TKPen.Actions.Value:gmatch('%S+') do act[#act+1]=s end local a=act[k] local st=#A>0 and at(k) or .48*at(k) local z=sat((f-st)/math.max(1,math.min(19,len*.245))) local w=m*sin(z*pi) "
                    g.set(mix,Center=lua(p,pt(".5+(a=='揺' and .021*w*sin(z*pi*3) or 0)",".5+(a=='落' and (1-smooth(z))*.225*m or 0)")),Blend=lua(p,"(a=='落' and smooth(z*6) or 1)*smooth((1-t)*10)"))
                    for side in [-1,1]:
                        tag='Half'+('L' if side<0 else 'R')+str(i)
                        mask=g.mask(tag,'.5','.5',1,1)
                        g.set(mask,Center=pt(op+'.Center.X+'+str(.5*side),'.5'))
                        g.mix(op,lua(p,"a=='割' and w>.001 and 1 or 0"),mask,name='Split'+tag,Center=lua(p,pt('.5+w*'+str(.022*side),'.5')))
                    g.set(mix,Blend=lua(p,"(a=='割' and w>.001 and 0 or a=='落' and smooth(z*6) or 1)*smooth((1-t)*10)"))
        if key=='Z01':g.end='MixReading'
    if key in ('Z05','N03','N04','N05','N06','Z10'):
        # Work on transparent type before placing it over the optional backdrop.
        g.set('MixEcho',Background=link('EmptyBase'));src=g.end
        if key=='N05':
            g.num('Light','光の広がり',15,1,50);g.num('Blink','点灯の揺れ',.32,0,.6)
            for i in range(1,13):g.set('Letter'+str(i),**outline('InkEcho',.045))
            g.fx('Tube','Glow',XGlowSize='TKVoice.Light*.38',Glow=.52)
            g.fx('Bloom','Glow',XGlowSize='TKVoice.Light*1.22',Glow=.27)
            g.fx('Tint','BrightnessContrast',Gain=.57)
            g.mix(src,1,name='SharpCore')
            g.fx('Ignite','BrightnessContrast',Gain=lua(clock,'1-V.Blink*(1-V.Reduce)*math.exp(-t*7)*(1-cos(31*t))'))
        if key=='N03':
            g.num('Depth','押し出しの厚さ',1,0,2)
            for i in range(1,13):g.set('Letter'+str(i),AngleY=lua(clock,'m*(48*(1-smooth(t*3))+9*sin(t*pi*2))'))
            g.pixel('Side',[f'a1*{v}' for v in ('n1','n2','n3')]+['a1'],rgb('InkEcho'))
            side=g.end;g.end='EmptyBase'
            for i in range(12,0,-1):
                g.mix(side,1,name='Slice'+str(i),Center=lua(clock,pt('.5+V.Depth*'+str(.00115*i)+'*(.55+m*cos(t*pi))','.5-V.Depth*'+str(.00155*i))))
            g.mix(src)
            g.fx('Approach','Transform',Size=lua(clock,'1-.28*m*(1-smooth(t*3.4))'),Angle=lua(clock,'-7*m*(1-smooth(t*3))'))
        if key=='N04':
            g.num('Band','帯の幅',.075,.01,.3)
            mask=g.mask('Strip',.5,.5,'TKVoice.Band',1.6,Angle=-21,SoftEdge=.055)
            g.set(mask,Center=lua(clock,pt('-.25+t*1.5','.5')))
            g.pixel('Shimmer',['a1*n1','a1*n2','a1*n3','a1'],rgb('InkEcho'))
            g.mix(g.end,1,mask,src,name='Polish')
        if key=='N06':
            g.num('Tile','断片の細かさ',30,8,70,True)
            g.end='EmptyBase'
            for i in range(8):
                z=clock+f'local d=(1-smooth((math.min(t,1-t)-{i}*.013)*4.8))*m '
                g.end,behind=src,g.end
                a='floor(abs(sin(floor(x*n1)*91+floor(y*n1*.56)*47)*319.7))'
                v=f'if({a}-8*floor({a}/8)=={i},1,0)'
                g.pixel('Shard'+str(i),[c+'*'+v for c in ['r1','g1','b1','a1']],['TKVoice.Tile'])
                g.mix(g.end,1,back=behind,Center=lua(z,pt('.5+d*'+str(round(.32*math.sin(2.4*i),4)),'.5+d*'+str(round(.4*math.cos(2.4*i),4)))))
        if key=='Z10':
            g.num('Invert','文字の内側を抜く',1,0,1,True)
            g.pixel('Matte',[c+'*(a1+n4*(1-2*a1))' for c in ['n1','n2','n3']]+['a1+n4*(1-2*a1)'],['TKVoice.Invert>0 and '+bg+' or '+fg for bg,fg in zip(rgb('InkBase'),rgb('TKPen'))]+['TKVoice.Invert'])
            return g
        if key=='Z05':
            g.num('GlitchMode','乱れ　0両端 1登場 2退場 3常時',0,0,3,True);g.num('Grain','更新間隔（F）',6,3,24,True)
            pre=clock+'local a=V.GlitchMode local r=m*(a==3 and 1 or math.max(a~=2 and 1-smooth(t*4) or 0,a~=1 and 1-smooth((1-t)*4) or 0)) local j=math.floor(f/V.Grain) '
            g.fx('RedDrift','Transform',Center=lua(pre,pt('.5+r*.009*sin(j*57+1)','.5')))
            g.end=src;blue=g.fx('BlueDrift','Transform',Center=lua(pre,pt('.5-r*.009*sin(j*57+1)','.5')))
            # Keep the core white. Only the displaced part receives the accent.
            g.palette('DriftInk','色ずれの色',GREEN)
            g.end='RedDrift'
            fringe=[f'{c}1+max(0,a2-a1)*n{i}' for i,c in enumerate('rgb',1)]
            g.pixel('Split',fringe+['max(a1,a2)'],rgb('DriftInk'),second=blue)
            split=g.end
            for i in range(4):
                mask=g.mask('Tear'+str(i),.5,.5,1.4,.023+i*.007)
                g.set(mask,Center=lua(pre,pt('.5',f'.5+.24*sin(j*77+{i}*32)')))
                g.mix(split,lua(pre,'sat(r)'),mask,name='Jump'+str(i),Center=lua(pre,pt(f'.5+.045*r*sin(j*31+{i}*17)','.5')))
            g.pixel('Scan',[c+'*(1-n1*(.09+.075*sin(y*1350)))' for c in ('r1','g1','b1')]+['a1'],[lua(pre,'sat(r)*(.9+.1*sin(j*31))')])
        g.mix(g.end,back='MixBase',name='FinalType')
    return g
