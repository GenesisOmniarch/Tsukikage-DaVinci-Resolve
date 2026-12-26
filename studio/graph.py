"""Edit the base graphs in memory, retaining their input numbers and typography."""
import json,re,math
from pathlib import Path
root=Path(__file__).resolve().parents[1]
base=Path(__file__).resolve().parent/'base'
WHITE=(1,1,1)
# Decorative swatches are independent of the initial text fill.
LAVENDER=(.78824,.69804,.98824)
CREAM=(1,.96471,.91765)
def q(x):return json.dumps(x,ensure_ascii=False)
def link(op,port='Output'):return (op,port)
def expr(v):
    if isinstance(v,tuple):return f'SourceOp = "{v[0]}", Source = "{v[1]}"'
    if isinstance(v,str) and not v.startswith('='):return 'Expression = '+q(v)
    return 'Value = '+q(v[1:] if isinstance(v,str) else v)
def inp(k,v):return f'          {k} = Input {{ {expr(v)}, }},\n'
def lua(code,out):return ':'+code+' return '+str(out)
def pt(x,y):return f'Point({x},{y})'
def rgb(name):
    return [name+'.'+(c+'1' if name in ['TKPen','TKVoice'] else 'TopLeft'+c) for c in ['Red','Green','Blue']]
def channels(col,suffix='1',prefix=''):
    return {prefix+k+suffix:v for k,v in zip(('Red','Green','Blue'),rgb(col) if isinstance(col,str) else col)}
shape=dict(Width=1920,Height=1080,UseFrameFormatSettings=1)
clock='local V=TKVoice local v=V.Vertical>0 local f=(time-comp.RenderStart-V.Delay)*V.Tempo local len=math.max(1,comp.RenderEnd-comp.RenderStart+1) local function sat(a) return math.min(1,math.max(0,a)) end local t=sat(f/math.max(1,len-1)) local function smooth(x) x=sat(x) return x*x*(3-2*x) end local pi=math.pi local sin,cos=math.sin,math.cos local m=V.Motion*(1-V.Reduce) '
strings="""local pat='.['..string.char(128)..'-'..string.char(191)..']*' local nl=string.char(10) local function split(s) local a={} for r in (s:gsub(string.char(13),'')..nl):gmatch('([^'..nl..']*)'..nl) do a[#a+1]=r end return a end local function chars(s) local a={} for ch in s:gmatch(pat) do a[#a+1]=ch end return a end local function vt(s) if not v then return s end local a=chars(s) local rep={['、']='︑',['。']='︒',['「']='﹁',['」']='﹂',['ー']='丨',['…']='︙'} for i,ch in ipairs(a) do a[i]=rep[ch] or ch end return table.concat(a,nl) end local function nums(s) local a={} for x in s:gmatch('%-?%d+') do a[#a+1]=tonumber(x) end return a end """
rows=clock+strings+"""local L=split(TKPen.Original.Value) local n=#L local T=nums(TKPen.LineStarts.Value) local j=1 for k=1,n do T[k]=T[k] or (k-1)*len/n if f>=T[k] then j=k end end T[n+1]=len local u=sat((f-T[j])/math.max(1,T[j+1]-T[j])) local s=L[j] or '' """
class Graph:
    def __init__(self,src='一斉フェード',light=False):
        s=(base/(src+'.setting')).read_text('utf8')
        self.controls=[l for l in s.splitlines() if ' = InstanceInput ' in l]
        self.end=re.search(r'MainOutput1 = InstanceOutput { SourceOp = "(\w+)"',s)[1]
        self.nodes=dict(re.findall(r'^      (\w+) = (\w+ \{\n.*?^      \},\n)',s,re.M|re.S))
        self.id=200;self.cat='Titles'
        if light:
            # In a minimal graph InkEcho has no subtitle layers, only accents.
            for channel,value in zip(('Red','Green','Blue'),LAVENDER):
                self.default('TopLeft'+channel,value,'InkEcho')
            self.nodes={k:v for k,v in self.nodes.items() if k in ['TKPen','TKVoice','InkBase','InkRead','InkRuby','InkEcho','TKNight','EmptyBase','MixBase']}
            self.end='MixBase'
            self.hide('KanaRight','ReadRight','RubyRight','SpaceRatio','AlignColumn','Reading','Rubies','LineStarts','ShowRuby','ShowKana','KanaScale','RubyScale')
            self.controls=[x for x in self.controls if not any(k in x for k in ['InkRead','InkRuby','ControlGroup = 2,'])]
        if 'TKPen' in self.nodes and not self.has('Motion') and src!='基本・歌詞と読み':self.show('TKVoice','Motion','動きの強さ','Default = 1, ')
    def has(self,k):return any('Source = "'+k+'"' in l for l in self.controls)
    def hide(self,*keys):
        self.controls=[l for l in self.controls if not any('Source = "'+k+'"' in l for k in keys)]
    def show(self,op,k,name='',extra='',slot=None):
        self.id+=1
        self.controls.append(f'        {slot or "Input"+str(self.id)} = InstanceInput {{ SourceOp = "{op}", Source = "{k}", '+('Name = '+q(name)+', ' if name else '')+extra+'Page = "Controls", },')
    def set(self,op,**params):
        s=self.nodes[op]
        for k,v in params.items():
            r=r'^          '+k+r' = Input .*?\n'
            if re.search(r,s,re.M):s=re.sub(r,lambda _:inp(k,v),s,flags=re.M)
            else:s=s.replace('Inputs = {\n','Inputs = {\n'+inp(k,v),1)
        self.nodes[op]=s
    def get(self,op,k):return json.loads(re.search('^          '+k+r' = Input .*?Expression = (".*?"), },',self.nodes[op],re.M)[1])
    def default(self,k,val,op='TKPen'):
        self.set(op,**{k:'='+val if isinstance(val,str) else val})
        tail='INPS_DefaultText' if isinstance(val,str) else 'INP_Default'
        self.nodes[op]=re.sub(r'(^          '+k+r' = \{ LINKS_Name.*?'+tail+r' = )(".*?"|[-.\d]+),',lambda m:m[1]+q(val)+',',self.nodes[op],flags=re.M)
        self.controls=[re.sub(r'Default = [\d.-]+,','Default = '+q(val)+',',x) if f'SourceOp = "{op}", Source = "{k}"' in x else x for x in self.controls]
    def rename_color(self,op,label):
        field='Red1' if op in ('TKPen','TKVoice') else 'TopLeftRed'
        key=f'SourceOp = "{op}", Source = "{field}", '
        self.controls=[re.sub(r'Name = "[^"]*"',lambda _: 'Name = '+q(label),line)
                       if key in line else line for line in self.controls]
    def user(self,op,k,title,spec):
        self.nodes[op]=self.nodes[op].replace('UserControls = ordered() {\n','UserControls = ordered() {\n'+f'          {k} = {{ LINKS_Name = "{title}", {spec}, INP_Passive = false, ICS_ControlPage = "Controls", }},\n',1)
    def num(self,k,title,val=0,lo=0,hi=1,integer=False):
        check=integer and lo==0 and hi==1
        ctrl='CheckboxControl' if check else 'SliderControl'
        self.set('TKVoice',**{k:val})
        self.user('TKVoice',k,title,f'LINKID_DataType = "Number", INPID_InputControl = "{ctrl}", INP_Default = {val}, INP_Integer = {str(integer).lower()}, INP_MinScale = {lo}, INP_MaxScale = {hi}, INP_MinAllowed = {lo}, INP_MaxAllowed = {hi}')
        self.show('TKVoice',k,title,f'Default = {val}, ')
    def text(self,k,title,val='',lines=2):
        if '          '+k+' = Input' not in self.nodes['TKPen']:
            self.user('TKPen',k,title,f'LINKID_DataType = "Text", INPID_InputControl = "TextEditControl", TEC_Lines = {lines}, TEC_Wrap = false, INPS_DefaultText = ""')
        self.default(k,val);self.hide(k);self.show('TKPen',k,title)
    def palette(self,name,title,colors):
        self.add(name,'Background',**shape,**channels(colors,'','TopLeft'))
        group=self.id+10
        for i,(c,v) in enumerate(zip(['Red','Green','Blue'],colors)):self.show(name,'TopLeft'+c,title if not i else '',f'ControlGroup = {group}, Default = {v}, ')
    def add(self,name,kind,**kw):
        assert name not in self.nodes,name
        j=len(self.nodes)
        self.nodes[name]=kind+' {\n        NameSet = true,\n        Inputs = {\n'+''.join(inp(k,v) for k,v in kw.items())+'        },\n        ViewInfo = OperatorInfo { Pos = { '+str(115*(j%12))+', '+str(500+(j//12)*55)+' } },\n      },\n'
        return name
    def mix(self,front,amount=1,mask=None,back=None,name=None,**kw):
        if mask:kw['EffectMask']=link(mask,'Mask')
        name=name or 'Over'+front
        self.end=self.add(name,'Merge',Background=link(back or self.end),Foreground=link(front),Blend=amount,**kw)
        return name
    def label(self,name,txt,size,center,col='TKPen',**kw):
        d=dict(**shape,VerticalJustificationNew=3,HorizontalJustificationNew=3,Font='TKPen.Font',Style='TKPen.Style',StyledText=txt,Center=center,Size=size,**channels(col))
        d.update(kw)
        return self.add(name,'TextPlus',**d)
    def mask(self,name,x,y,w,h,kind='RectangleMask',**kw):
        return self.add(name,kind,MaskWidth=1920,MaskHeight=1080,Center=pt(x,y),Width=w,Height=h,**kw)
    def rect(self,name,x,y,w,h,col,alpha=1,kind='RectangleMask',**kw):
        mask=self.mask(name+'Mask',x,y,w,h,kind,**kw)
        bg=self.add(name,'Background',**shape,EffectMask=link(mask,'Mask'),**channels(col,'','TopLeft'))
        return self.mix(bg,alpha)
    def fx(self,name,kind,**params):
        self.end=self.add(name,kind,Input=link(self.end),**params)
        return self.end
    def pixel(self,name,forms,args=(),second=None):
        d={'Image1':link(self.end)}
        if second:d['Image2']=link(second)
        for i,a in enumerate(args,1):d['NumberIn'+str(i)]=a
        for k,v in zip(['Red','Green','Blue','Alpha'],forms):d[k+'Expression']='='+v
        self.end=self.add(name,'Custom',**d)
        return self.end
    def render(self):
        return '{\n  Tools = ordered() {\n    TSUKIKAGE = MacroOperator {\n      NameSet = true,\n      Inputs = ordered() {\n'+'\n'.join(self.controls)+'\n      },\n      Outputs = {\n        MainOutput1 = InstanceOutput { SourceOp = "'+self.end+'", Source = "Output", },\n      },\n      ViewInfo = GroupInfo { Pos = { 0, 0 } },\n      Tools = ordered() {\n'+''.join('      '+k+' = '+v for k,v in self.nodes.items())+'      },\n    },\n  },\n}\n'
