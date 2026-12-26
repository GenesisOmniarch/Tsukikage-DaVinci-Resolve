from typography import *

def manga():
    g=Graph(light=True)
    g.default('Original','まぶたを閉じて\n君を探した\n夜が明ける。')
    g.default('Vertical',1,'TKVoice')
    tint(g,'InkBase',(.99,.967,.91));tint(g,'InkEcho',(.91,.234,.143))
    g.num('Gutter','枠線の太さ',.008,.002,.016)
    g.num('Caption','セリフ枠を表示',1,0,1,True)
    g.num('Turn','順に開く',1,0,1,True)
    g.palette('FrameEdge','枠と文字の縁',(.045,.04,.063))
    # Transparent windows for V1. Tokyo-style right to left reading order.
    boxes=[(.761,.5,.416,.91),(.282,.733,.47,.444),(.282,.267,.47,.444)]
    for j,(x,y,w,h) in enumerate(boxes):
        p=clock+strings+f"local k={j} local line=split(TKPen.Original.Value)[k+1] or '' local n=math.max(1,#chars(line)) local a=V.Turn>0 and smooth((t-k*.285)*10*m) or 1 local size=math.min(.028,(v and (k==0 and .362 or .171) or .344)/n)*V.MainScale "
        for l,(d,c) in enumerate([(.004,'InkBase'),(.004,'FrameEdge')]):
            decor(g,'Edge'+str(j)+str(l),x,y,w+d,h+d*1.7778,c,1,Solid=0,BorderWidth='TKVoice.Gutter*'+str(.95 if l==0 else .45))
        decor(g,'Shutter'+str(j),x,y,w,h,'InkBase',lua(p,'1-a'))
        for l,(d,c) in enumerate([(.0036,'FrameEdge'),(0,'InkBase')]):
            tag='Balloon'+str(j)+str(l)
            g.rect(tag,.5,.5,lua(p,f'(v and size*1.7 or size*n+.033)+{d}'),lua(p,f'(v and size*n*1.84+.05 or size*3.2)+{d*1.77}'),c,lua(p,"line~='' and a*V.Caption or 0"),CornerRadius=.27)
            g.set(tag+'Mask',Center=lua(p,pt(f'{x}+(v and {w*.37} or 0)+V.OffsetX',f'{y}+(v and 0 or {h*.325})+V.OffsetY')))
        g.mix(g.label('Voice'+str(j),lua(p,'Text(vt(line))'),lua(p,'size'),lua(p,pt(f'{x}+(v and {w*.37} or 0)+V.OffsetX',f'{y}+(v and 0 or {h*.325})+V.OffsetY'))),lua(p,'a*V.Caption'))
        g.set('Voice'+str(j),**outline('FrameEdge',.068))
        decor(g,'Mark'+str(j),x-w*.435,y-h*.5+.038,.032,.008,'InkEcho',lua(p,'a'))
    return g

def video():
    g=Graph(light=True)
    g.cat='Effects'
    g.controls=[]
    g.end=g.add('InA','Transform',Size=1)
    g.show('InA','Input',slot='MainInput1')
    return g

def sprites():
    g=video()
    g.num('Phase','切替　0瞬き 1口の開閉 2指定区間 3手動',0,0,3,True)
    g.num('Period','周期（F）',82,2,300,True)
    g.num('HoldF','表示時間（F）',4,1,60,True)
    g.num('ShiftF','最初の表示（F）',23,0,6000,True)
    g.num('Talk','口の周期（F）',7,2,30,True)
    g.text('Intervals','開始F 終了F（改行で追加）','12 17\n29 34\n56 66')
    g.num('SwitchOn','手動で表示',1,0,1,True)
    g.num('Opposite','表示を反転',0,0,1,True)
    p=clock+strings+"""local k=V.Phase local h=f-V.ShiftF local on=h>=0 and h%V.Period<V.HoldF if k==1 then on=h>=0 and h%V.Talk<math.min(V.HoldF,V.Talk-1) elseif k==2 then on=false for _,line in ipairs(split(TKPen.Intervals.Value)) do local z=nums(line) if #z==2 and z[1]<=f and f<z[2] then on=true end end elseif k==3 then on=V.SwitchOn>0 end """
    g.mix('InA',lua(p,'(on~=(V.Opposite>0)) and 1 or 0'),back='EmptyBase',name='Exposure')
    return g

def ensemble():
    g=video()
    g.num('Count','人数',3,2,6,True)
    g.num('Seat','左からの順番',1,1,6,True)
    g.num('Cropped','縦長に切り抜く',1,0,1,True)
    g.num('PortraitScale','人物の倍率',1,.15,2)
    g.num('Pan','人物の左右',0,-.5,.5)
    g.num('Rise','人物の上下',0,-.5,.5)
    g.num('Solo','歌唱中（0で全員）',0,0,6,True)
    g.num('ShadowLevel','待機時の明るさ',.48,.1,1)
    g.num('LabelOn','パートを表示',1,0,1,True)
    g.text('Role','パート名','VOCAL',1)
    g.palette('PartInk','パートの線の色',(.97,.74,.33))
    g.palette('PartText','パート名の色',WHITE)
    p=clock+'local w=1/V.Count local x=(math.min(V.Seat,V.Count)-.5)*w local a=(V.Solo==0 or V.Solo==V.Seat) and 1 or 0 '
    g.set('InA',Center=lua(p,pt('x+V.Pan','.5+V.Rise')),Size='TKVoice.PortraitScale')
    g.fx('PartGain','BrightnessContrast',Gain=lua(p,'a+(1-a)*V.ShadowLevel'))
    mask=g.mask('Pane',.5,.5,lua(p,'V.Cropped>0 and w-.004 or 3'),1)
    g.set(mask,Center=lua(p,pt('x','.5')))
    g.mix('PartGain',1,mask,back='EmptyBase',name='PaneView')
    for tag,y,h,c,amount in [('Foot',.116,.075,'InkBase','V.LabelOn*.81'),('Cue',.074,.006,'PartInk','V.LabelOn*a')]:
        g.rect(tag,.5,y,lua(p,'w*.76'),h,c,lua(p,amount))
        g.set(tag+'Mask',Center=lua(p,pt('x',y)))
    g.mix(g.label('PartName','Text(TKPen.Role.Value)',.018,lua(p,pt('x','.116')),'PartText',Font='=Yu Gothic',Style='=Bold'),lua(p,'V.LabelOn*(.55+a*.45)'))
    return g

def photos():
    g=video()
    g.num('FormatPhoto','配置　0手動 1左 2中央 3右 4三枚組',4,0,4,True)
    g.num('FrameWidth','余白',.012,0,.05)
    g.num('PhotoSize','倍率',1,.12,1.5)
    g.num('TurnPhoto','傾き',0,-45,45)
    g.num('PhotoX','位置 X',.5,0,1)
    g.num('PhotoY','位置 Y',.5,0,1)
    g.num('DriftPhoto','浮き上がり',.019,0,.12)
    g.palette('Stock','台紙の色',(.99,.964,.88))
    g.end='EmptyBase'
    decor(g,'BackShade',.505,.477,'0.87+TKVoice.FrameWidth*2','.856+TKVoice.FrameWidth*3.5556',(.02,.014,.04),.54,SoftEdge=.016)
    decor(g,'Mount',.5,.487,'0.87+TKVoice.FrameWidth*2','.856+TKVoice.FrameWidth*3.5556','Stock')
    m=g.mask('Window',.5,.5,.87,.83)
    sheet=g.mix('InA',1,m)
    g.end='EmptyBase'
    for k,(x,y,r,z) in enumerate([(.215,.538,8,.358),(.779,.506,-8,.36),(.496,.474,-2,.416)]):
        j=[1,3,2][k]
        p=clock+f'local a=V.FormatPhoto local multi=a==4 local j={j} local show=multi or a==j or (a==0 and j==2) local dx,dy=V.PhotoX-.5,V.PhotoY-.5 local h=(smooth(t)-.5)*V.DriftPhoto '
        g.mix(sheet,lua(p,'show and 1 or 0'),name='Card'+str(j),Center=lua(p,pt(f'dx+(a==0 and .5 or {x})',f'dy+(a==0 and .5 or {y})+h')),Size=lua(p,f'V.PhotoSize*(a==0 and .84 or {z})'),Angle=lua(p,f'V.TurnPhoto+(a==0 and 0 or {r})'))
    return g

def cube():
    g=video()
    g.num('Print','色調　0月夜 1夕映え 2銀塩',0,0,2,True)
    g.num('MixPrint','濃さ',.74)
    # 2x2x2 RGB cubes, trilinear interpolation. Work in straight color, then premultiply again.
    colors=[
      ['06132a','c45743','37ab84','dfc47f','424c9a','b786c5','72d8dc','e0f5ff'],
      ['240f29','ea583a','9a9739','ffd578','405084','db839c','85bba2','fff2d6'],
      ['131522','555365','a7a6a3','e6e2d0','272939','646371','b9b9af','fff9eb']]
    inter=['min(1,max(0,'+c+'1/max(a1,.00001)))' for c in 'rgb']
    prev='InA'
    for k,C in enumerate(colors):
        forms=[]
        for j,c in enumerate('rgb'):
            terms=[]
            for n,code in enumerate(C):
                terms.append(str(round(int(code[2*j:2*j+2],16)/255,5))+'*'+'*'.join('i'+str(a+1) if n&(1<<a) else '(1-i'+str(a+1)+')' for a in range(3)))
            forms.append(f'{c}1*(1-n1)+n1*a1*('+'+'.join(terms)+')')
        layer(g,'Cube'+str(k),forms+['a1'],[f'TKVoice.Print=={k} and TKVoice.MixPrint or 0'],inter)
    return g

def ascii_ink():
    g=video()
    g.num('Across','横の文字数',88,28,192,True)
    g.num('Strength','文字絵の濃さ',1)
    g.num('Negative','明暗を反転',0,0,1,True)
    g.palette('ASCIIInk','文字色',WHITE)
    g.palette('ASCIIPaper','紙色',(.025,.065,.094))
    # Build a glyph atlas entirely from Text+. Every pixel samples the glyph selected by cell luminance.
    g.end='EmptyBase'
    for k,ch in enumerate(' .:-=+*#%@'):
        if k:
            g.mix(g.label('Symbol'+str(k),'='+ch,.118,pt((k+.5)*.1,.5),'ASCIIInk',Font='=Consolas',Style='=Bold'))
    atlas=g.end;g.end='InA'
    inter=['(floor(x*n1)+.5)/n1','(floor(y*n1*.31640625)+.5)/(n1*.31640625)','x*n1-floor(x*n1)','y*n1*.31640625-floor(y*n1*.31640625)']
    lum='(.27*getr1b(i1,i2)+.63*getg1b(i1,i2)+.1*getb1b(i1,i2))'
    coord=f'(floor(min(9,max(0,10*sqrt(max(0,n2+(1-2*n2)*{lum})))))+i3)*.1,.5+(i4-.5)*.25'
    forms=[f'{c}1*(1-n3)+n3*a1*(get{c}2b({coord})+(1-geta2b({coord}))*{bg})' for c,bg in zip('rgb',['n4','n5','n6'])]
    layer(g,'TypeScreen',forms+['a1'],['TKVoice.Across','TKVoice.Negative','TKVoice.Strength']+rgb('ASCIIPaper'),inter,atlas)
    return g

added={'K09':gloss,'O05':board,'O07':manga,'N13':near,
       'Z12':cube,'Z14':sprites,'Z15':ensemble,'Z17':photos}
modes={'K04':poster,'N04':polished,'N12':droplets,'Z10':behind}
