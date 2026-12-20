"""Self contained Fusion macros. Letter, reading and ruby glyphs use the shared 12-cell layout."""
from cards import *

catalog={'A01':'マスク出現','A08':'縦線連動','A10':'帯ワイプ','B10':'取り消し線','B16':'鏡面リフレクト','B19':'一字段差','C19':'音楽プレイヤー','D15':'回転ズーム'}
samples={'A01':('月が昇る','つきがのぼる'),'A08':('光を辿る','ひかりをたどる'),'A10':('夜を越えて','よるをこえて'),'B10':('忘れたはず','わすれたはず'),'B16':('水鏡','みずかがみ'),'B19':('揺らめく','ゆらめく')}

def color(g,op,col):
    for key,v in zip(('Red1','Green1','Blue1') if op=='TKPen' else ('TopLeftRed','TopLeftGreen','TopLeftBlue'),col):
        g.default(key,v,op)

# Work in the same 1920 x 1080 coordinate system as the shared type engine.
# The word, guide, band and reflection have a common anchor independent of duration.
geom=clock+"""local pat='.['..string.char(128)..'-'..string.char(191)..']*' local text=TKPen.Original.Value if v then text=text:gsub('[a-zA-Z0-9]+','X') end local _,nn=text:gsub(pat,'') local n=math.min(12,math.max(1,nn)) local p=math.min(v and 183 or 305,(v and 850 or 1490)/n) local em=math.min(v and 205 or 355,(v and 949 or 1730)/n)*V.MainScale local span=(n-1)*p*V.SpaceRatio+em*.84 local x=960+V.OffsetX*1920 local y=540+V.OffsetY*1080 local ruby=V.ShowRuby>0 and TKPen.Rubies.Value~='' and 1 or 0 local extra=math.min(108,em*.40+13)*ruby """
def axes(g,name,pre,u,d,w,h,col=None,alpha=1):
    # u points in reading direction; d is positive above (to the right in vertical setting).
    code=pre+f'local u0,d0,sw,sh={u},{d},{w},{h} '
    args=[lua(code,expr) for expr in ['(x+(v and d0 or u0))/1920','(y+(v and -u0 or d0))/1080','math.max(0,v and sh or sw)/1920','math.max(0,v and sw or sh)/1080']]
    node=name+'Mask' if col else name
    ret=g.rect(name,*args,col,alpha) if col else g.mask(name,*args)
    g.set(node,Center=lua(code,pt('(x+(v and d0 or u0))/1920','(y+(v and -u0 or d0))/1080')))
    return ret

def typeset(key):
    g=Graph()
    g.hide('LineStarts','Motion','Tempo','AlignColumn')
    for k in ['Echo','SmallEcho','JoinEcho','MixEcho','InkEcho']:del g.nodes[k]
    g.controls=[x for x in g.controls if not 'SourceOp = "InkEcho"' in x]
    g.set('MixLetter1',Background=link('EmptyBase'))
    g.default('Original',samples[key][0]);g.default('Reading',samples[key][1])
    g.default('Style','Bold' if key in ('A10','A08') else 'Demibold')
    if key in ('A10','A08'):g.default('Font','Yu Gothic')
    color(g,'InkBase',(.012,.023,.076));color(g,'TKPen',(.995,.992,.975))
    if key in ('B16','B19'):g.hide('Delay')
    else:g.num('EntryFrames','演出の長さ (F)',24 if key!='B10' else 16,1,150,True)
    pre=geom
    if key=='B16':
        g.num('Falloff','反射の濃さ',.79);g.num('Seam','水面までの余白',.024,0,.5)
        g.num('Depth','反射の長さ',.88,.2,1.8)
        pre+='local lift=em*(.353+V.Seam) if v then x=x+lift else y=y+lift end '
    elif key=='B19':
        g.num('StepAmount','段差（字）',.246,0,.8);g.num('SwapStep','先頭を下げる',0,0,1,True)
    else:
        pre+='local hold=math.ceil(len*.20) local delay=math.min(V.Delay,math.max(0,len-2-hold)) local now=time-comp.RenderStart-delay local q=len<=2 and 1 or sat(now/math.max(1,math.min(V.EntryFrames,len-1-delay-hold))) '
    if key in ('A01','A08','A10','B10'):
        if key!='A10':g.num('Stroke','線の太さ (px)',2 if key=='A01' else 4 if key=='A08' else 15,1,45)
        if key=='A01':g.num('GuideLine','下線を表示',1,0,1,True)
        if key=='B10':
            g.num('Overhang','左右の余白（字）',.31,0,2)
            g.num('StrikeOffset','線の高さ（字）',0,-.6,.6)
            g.default('Delay',5,'TKVoice')
        g.palette('MarkInk','帯の色' if key=='A10' else '線の色',(1,.188,.25) if key=='B10' else (1,1,1))
    # Keep the shared small-kana positioning, Japanese punctuation and ruby mapping.
    for i in range(1,13):
        letter='Letter'+str(i)
        src=g.get(letter,'Center')
        tail=src[src.index(' if v and #ch==3'):].replace('x/1920+TKVoice.OffsetX,1-y/1080+TKVoice.OffsetY','x/1920,1-y/1080')
        pos=pre+f'local i={i} local ch=Letter{i}.StyledText.Value local h=(i-(n+1)/2)*p*V.SpaceRatio local scale=em/V.MainScale local d=0 '
        if key=='B19':pos+='d=em*V.StepAmount*(i%2==0 and -1 or 1)*(1-2*V.SwapStep) '
        pos+='x=x+(v and d or h) y=1080-y+(v and h or -d) '
        sz=pre+f"local ch=Letter{i}.StyledText.Value local _,cc=ch:gsub(pat,'') "
        g.set(letter,Center=':'+pos+tail,Size=lua(sz,'em/math.max(1,cc)/1920'))
        g.set('Mix'+letter,Blend=lua(pre,f'(nn>0 and n>={i}) and 1 or 0'))
    for i in range(1,5):
        k='Ruby'+str(i)
        e=g.get(k,'Center').replace('em*.49+size*.51+3','em*.414+size*.51+3')
        e=e[:e.rindex('if v and TKVoice.AlignColumn>0')]+ 'return Point(x/1920,1-y/1080)'
        if key=='B19':
            e=e.replace('return Point(x/1920,1-y/1080)','local pad=TKVoice.StepAmount*em if v then x=math.max(x,960+1920*TKVoice.OffsetX+gap+pad) else y=math.min(y,540-1080*TKVoice.OffsetY-gap-pad) end return Point(x/1920,1-y/1080)')
        g.set(k,Center=e)
    # A separate reading channel leaves a clean reflection and a single strike.
    below='em*.51+34'
    if key=='B16':below='2*lift+em*.48+38'
    if key=='B19':below='em*(.51+V.StepAmount)+38'
    g.set('Reading',Center=lua(pre+'local d='+below+' ',pt('(x-(v and d or 0))/1920','(y-(v and 0 or d))/1080')))
    g.end='MixBase'
    face='MixRuby4'
    if key=='A01':
        a=pre+'local rise=1-(1-sat((q-.12)/.88))^3 local edge=em*.42+(v and extra or 0) local lift=(1-rise)*(2*edge+extra+10) '
        window=axes(g,'Gate',a,'0','(1-2*(v and 1 or 0))*(1100-edge)','4200','2200')
        g.mix(face,1,window,Center=lua(a,pt('.5+(v and lift/1920 or 0)','.5-(v and 0 or lift/1080)')))
        axes(g,'Underline',a,'0','(v and edge or -edge)','span*.92*smooth(q/.38)','V.Stroke','MarkInk',lua(a,'nn>0 and V.GuideLine*smooth(q/.2)*(1-smooth((q-.76)/.24)) or 0'))
    if key in ('A08','A10'):
        a=pre+'local a=span*.5+em*.065 local b=em*.982+extra '
        if key=='A08':
            a+='local head=smooth(q/.88) local tail=head '
        else:
            a+='local head=smooth(q/.56) local tail=smooth((q-.39)/.61) '
        window=axes(g,'Gate',a,'-a+a*tail','extra*.5','2*a*tail','b')
        g.mix(face,lua(a,'tail>0 and 1 or 0'),window)
        if key=='A08':
            axes(g,'LeadingEdge',a,'a*(head*2-1)','extra*.5','V.Stroke','b*(.8+.2*head)','MarkInk',lua(a,'nn>0 and smooth(q/.08)*(1-smooth((q-.88)/.12)) or 0'))
        else:
            axes(g,'PassingBand',a,'a*(head+tail-1)','extra*.5','2*a*(head-tail)','b','MarkInk',lua(a,'nn>0 and head>tail and 1 or 0'))
    if key in ('B10','B19'):
        g.mix(face)
        if key=='B10':
            a=pre+'local r=smooth(q) local w=span+em*V.Overhang*2 '
            axes(g,'RedStroke',a,'w*(r-1)/2','V.StrikeOffset*em','w*r','V.Stroke','MarkInk',lua(a,'nn>0 and r>0 and 1 or 0'))
    if key=='B16':
        # Flip about the line below the glyphs. Fade premultiplied RGB and alpha together.
        a=pre+'local axis=v and (x-lift)/1920 or (y-lift)/1080 '
        g.end='MixLetter12'
        g.fx('Reflected','Transform',FlipVert='1-TKVoice.Vertical',FlipHoriz='TKVoice.Vertical',Center=lua(a,pt('v and 2*axis-.5 or .5','v and .5 or 2*axis-.5')))
        dist='if(n1>.5,(n2-x)*1920,(n2-y)*1080)'
        fade='n4*min(1,max(0,1-('+dist+')/n3))*if(('+dist+')<0,0,1)'
        g.pixel('OpticalFade',[c+'*('+fade+')' for c in ['r1','g1','b1','a1']],['TKVoice.Vertical',lua(a,'axis'),lua(a,'em*V.Depth'),'TKVoice.Falloff'])
        g.mix('OpticalFade',back='MixBase')
        g.mix(face)
    g.set('MixReading',Background=link(g.end),Blend=lua(pre,"V.ShowKana*(TKPen.Reading.Value~='' and 1 or 0)"+('*smooth((q-.62)/.38)' if key.startswith('A') else '')))
    g.end='MixReading'
    return g

def player():
    g=video()
    g.nodes={k:n for k,n in g.nodes.items() if k in ['TKPen','TKVoice','InA','EmptyBase']}
    g.text('Song','曲名（空欄は横線）','',1)
    g.text('Artist','アーティスト（空欄は横線）','',1)
    g.show('TKPen','Font','表示書体','ControlGroup = 1, ')
    g.show('TKPen','Style','','ControlGroup = 1, ')
    g.default('Font','Yu Gothic');g.default('Style','Bold')
    g.num('CropPos','映像の左右位置',0,-1,1)
    g.num('ArtZoom','映像の倍率',1,1,3)
    g.num('StartPercent','開始位置（%）',0,0,100)
    g.num('EndPercent','終了位置（%）',100,0,100)
    g.show('TKVoice','Transparent','背景透過','Default = 0, ')
    g.default('Transparent',0,'TKVoice')
    g.palette('Night','背景色',(.01,.018,.061))
    g.palette('Ivory','曲名・記号の色',(1,.988,.959))
    g.palette('Brass','アーティストの色',(.94,.783,.491))
    g.palette('Elapsed','再生バーの色',(1,.97,.92))
    g.end='EmptyBase';g.mix('Night','1-TKVoice.Transparent')
    # Square at full clip height x .648, cropped from the original video.
    g.set('InA',Center=pt('.287+TKVoice.CropPos*(.324*TKVoice.ArtZoom-.18225)','.5'),Size='.648*TKVoice.ArtZoom')
    g.mix('InA',mask=g.mask('Artwork',.287,.5,.3645,.648))
    for k,y,w,h,col,s in [('Song',.675,.309,.042,'Ivory',.054),('Artist',.573,.204,.024,'Brass',.034)]:
        p=clock+strings+f'local name=TKPen.{k}.Value local count=math.max(1,#chars(name)) '
        g.rect(k+'Rule',.533+.5*w,y,w,h,col,lua(p,"name=='' and 1 or 0"))
        g.mix(g.label(k+'Text',lua(p,'Text(name)'),lua(p,f'math.min({s},.35/count)'),pt('.533',str(y)),col,HorizontalLeftCenterRight=-1,HorizontalJustificationNew=3))
    p=clock+'local pos=(V.StartPercent+(V.EndPercent-V.StartPercent)*t)/100 '
    g.rect('Rail',.711,.435,.356,.009,'Ivory',.31)
    g.rect('Played',lua(p,'.533+.178*pos'),.435,lua(p,'.356*pos'),.009,'Elapsed',lua(p,'pos>0 and 1 or 0'))
    g.rect('Knob',lua(p,'.533+.356*pos'),.435,.014625,.014625,'Elapsed',1,'EllipseMask')
    g.set('PlayedMask',Center=lua(p,pt('.533+.178*pos','.435')))
    g.set('KnobMask',Center=lua(p,pt('.533+.356*pos','.435')))
    # Vector transport glyphs. Use an analytic coverage ramp along the diagonal edges.
    for i,(cx,w,h,sgn) in enumerate([(.544,22,28,-1),(.616,46,56,1),(.687,22,28,1)]):
        name='Glyph'+str(i)
        xi=f'((x-{cx})*1920*{sgn}+{w/2})'
        dy='abs(y-.298)*1080'
        a=f'min(1,max(0,min({xi}+.5,({w}-{xi})*{h/(2*w)}-{dy}+.5)))'
        back=g.end;g.end='Ivory'
        g.pixel(name,[c+'*'+a for c in ('r1','g1','b1','a1')])
        g.mix(name,back=back)
        if i!=1:g.rect('Stop'+str(i),cx+sgn*.007,.298,.0022,.02592,'Ivory')
    return g

def spin():
    g=Graph(light=True)
    g.nodes={'TKVoice':g.nodes['TKVoice']}
    g.cat='Transitions';g.controls=[]
    for i,n in enumerate(('InA','InB')):
        g.add(n,'Transform');g.show(n,'Input',slot='MainInput'+str(i+1))
    g.num('Twist','回転角（度）',18,0,135)
    g.num('SpinBack','反時計回り',0,0,1,True)
    g.num('Magnify','最大倍率',1.86,1,4)
    g.num('Overlap','重なり（尺に対する割合）',.16,0,.6)
    g.num('AspectValue','画面の横幅 ÷ 高さ',1.77777778,.4,3)
    g.num('SpinBlur','動きのブレ',1,0,1,True)
    p=clock+'local phase=(t-.5)*2 local w=V.Overlap local alpha=w<=0 and (t<.5 and 0 or 1) or smooth(.5+phase/(2*w)) '
    for i,k in enumerate(('InA','InB')):
        # Both sides travel in the same direction. No transparent corner at any angle.
        a=p+('local u=sat(2*t) ' if not i else 'local u=sat(2-2*t) ')+f'local r=u*u local angle=V.Twist*(2*V.SpinBack-1)*{1-2*i}*r local rad=pi*angle/180 local fit=math.abs(cos(rad))+math.max(V.AspectValue,1/V.AspectValue)*math.abs(sin(rad)) '
        g.set(k,Angle=lua(a,'angle'),Size=lua(a,'math.max(1+(V.Magnify-1)*r,fit+.004*r)'),Edges=3,MotionBlur='TKVoice.SpinBlur',Quality=5,ShutterAngle=148)
    g.end='InA';g.mix('InB',lua(p,'alpha'))
    return g

def make_lyric(key):
    if key=='C19':return player()
    if key=='D15':return spin()
    return typeset(key)

