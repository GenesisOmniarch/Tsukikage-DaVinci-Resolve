import re,json,math,xml.etree.ElementTree as ET
from fractions import Fraction
from pathlib import Path
from score import fields,fit,save,units
from audio import bake
root=Path(__file__).resolve().parents[3]
def template(name):
    paths=[p for p in (root/'Edit').glob('*/月影/*.setting') if p.stem==name]
    if len(paths)!=1:raise ValueError('月影の登録名を確認し、DRFX全体を展開してください')
    return paths[0].read_text('utf8')
def q(v):return json.dumps(v,ensure_ascii=False)
def apply(src,params):
    for key,value in params.items():
        op,_,key=key.rpartition('.')
        if not op:op='TKPen' if isinstance(value,str) else 'TKVoice'
        if not re.fullmatch(r'\w+',op) or not re.fullmatch(r'\w+',key):raise ValueError('設定項目の名前を確認してください')
        a=re.search('^      '+op+r' = \w+ \{\n.*?^      },',src,re.S|re.M)
        if not a:continue
        s=a[0]
        s=re.sub('^          '+key+r' = Input .*$',lambda _:f'          {key} = Input {{ Value = {q(value)}, }},',s,flags=re.M)
        s=re.sub('(^          '+key+r' = \{ LINKS_Name.*?(?:INPS_DefaultText|INP_Default) = )("(?:\\.|[^"\\])*"|[-.\d]+),',lambda m:m[1]+q(value)+',',s,flags=re.M)
        src=src[:a.start()]+s+src[a.end():]
        src=re.sub('(SourceOp = "'+op+'", Source = "'+key+r'", .*?Default = )[-.\d]+,',lambda m:m[1]+q(value)+',',src)
    return src
def ascomp(src,span):
    end=span-1
    src=src.replace('    Template = MacroOperator','    TSUKIKAGE = MacroOperator',1)
    x=src[src.index('    TSUKIKAGE = '):src.rindex('  },\n}\n')]
    return '''Composition {
  CurrentTime = 0,
  GlobalRange = { 0, %d },
  RenderRange = { 0, %d },
  Tools = ordered() {
%s    MediaOut1 = MediaOut {
      Inputs = {
        Input = Input { SourceOp = "TSUKIKAGE", Source = "MainOutput1", },
        Index = Input { Value = "0", },
      },
    },
  },
}
'''%(end,end,x)
def phrase(r):
    s=r['original']
    starts=[0];words=['']
    for i,c in enumerate(s):
        if i and (s[i-1] in ' 、。？！をはへでがにと' or len(words[-1])>=6) and c not in '、。！？ゃゅょっー」』':
            starts.append(i);words.append('')
        words[-1]+=c
    times=[next((f for f,j in zip(r['starts'],r['parents']) if j>i),0) for i in starts]
    return '\n'.join(words),' '.join(map(str,times))
def prepare(song,folder,name='基本・歌詞と読み',preset=None):
    folder=Path(folder);folder.mkdir(exist_ok=True,parents=True)
    fps=song['fps'];data=song['rows'];base=preset or {}
    tick=Fraction(1,1)/Fraction(str(fps))
    for k in [24,30,60,120]:
        if abs(fps-k*1000/1001)<.001:tick=Fraction(1001,k*1000)
    def tm(x):
        n=x*tick
        return f'{n.numerator}/{n.denominator}s' if n.denominator>1 else f'{n.numerator}s'
    for r in data:fit(r)
    span=max(r['start']+r['frames'] for r in data)
    xml=ET.Element('fcpxml',version='1.10')
    res=ET.SubElement(xml,'resources')
    ET.SubElement(res,'format',id='r1',width='1920',height='1080',frameDuration=tm(1))
    ET.SubElement(res,'effect',id='r2',name='Basic Title',uid='.../Titles.localized/Bumper:Opener.localized/Basic Title.localized/Basic Title.moti')
    event=ET.SubElement(ET.SubElement(xml,'library'),'event',name='月影')
    seq=ET.SubElement(ET.SubElement(event,'project',name=song['title']),'sequence',format='r1',duration=tm(span),tcStart='0s',tcFormat='NDF')
    gap=ET.SubElement(ET.SubElement(seq,'spine'),'gap',offset='0s',start='0s',duration=tm(span))
    edits=[];last=0
    for i,r in enumerate(data,1):
        f=r['start'];d=r['frames']
        if f<last:raise ValueError(f'行の重複・順序を確認（{i}行目）')
        last=f+d
        title=ET.SubElement(gap,'title',ref='r2',name=r['original'],lane='1',offset=tm(f),duration=tm(d),start='0s')
        ET.SubElement(ET.SubElement(title,'text'),'text-style',ref='ts'+str(i)).text=r['original']
        ET.SubElement(ET.SubElement(title,'text-style-def',id='ts'+str(i)),'text-style',font='Yu Mincho',fontSize='86',fontColor='1 0.96 0.89 1',alignment='center')
        title_name=r.get('template',name)
        cfg=fields([{**r,'start':0}])
        if title_name not in ['基本・歌詞と読み','一句ずつ大表示','スクロール歌詞一覧','液状モーフィング','メッセージ画面','語を渡るカメラ']:cfg['LineStarts']=''
        if title_name=='一句ずつ大表示':
            cfg['Original'],cfg['LineStarts']=phrase(r);cfg['Reading']=cfg['Rubies']=''
        if title_name=='字幕トラック用歌詞':cfg['StyledText']=cfg.pop('Original')
        if 'actions' in r:cfg['Actions']=' '.join(r['actions'])
        if 'singer' in r:cfg['Parts']=r['singer']
        cfg.update(Transparent=1,Vertical=int(r.get('vertical',False)),ShowKana=0)
        cfg.update(base);cfg.update(r.get('settings',{}))
        setting=apply(template(title_name),cfg)
        (folder/f'{i:04}.comp').write_text(ascomp(setting,d),'utf8')
        values=[]
        for k,v in cfg.items():
            op,_,key=k.rpartition('.')
            op=op or ('TKPen' if isinstance(v,str) else 'TKVoice')
            values.append('{'+','.join(map(q,[op,key,v]))+'}')
        edits.append('{%d,%d,%s,{%s}}'%(f,d,q(title_name),','.join(values)))
    ET.indent(xml);(folder/'Lyrics.fcpxml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE fcpxml>\n'+ET.tostring(xml,encoding='unicode'),'utf8')
    plan=(Path(__file__).parent/'place.lua').read_text('utf8').replace('--PLAN--',',\n'.join(edits)).replace('local fps=30','local fps='+str(fps))
    (folder/'place.lua').write_text(plan,'utf8')
    (folder/'place-console.txt').write_text(' '.join(x.strip() for x in plan.splitlines() if not x.strip().startswith('--')),'utf8')
    cfg=fields(data);cfg.update(Title=song['title'],Ends=' '.join(str(r['start']+r['frames']) for r in data),Rate=fps,BPM=song.get('bpm') or 120,Parts=''.join(r.get('singer','A') for r in data))
    if song.get('notes'):cfg['Notes']='\n'.join(' '.join(map(str,x)) for x in song['notes'])
    for n in ['基本・歌詞と読み','スクロール歌詞一覧','歌い出しと間奏']+(['音程ガイド'] if song.get('notes') else []):
        s=apply(template(n),{**cfg,**base})
        (folder/(n+'.setting')).write_text(s,'utf8')
    if song.get('beats'):
        t=[0.]*span
        for a in song['beats']:
            for j in range(max(0,a),min(span,a+round(fps*.6))):t[j]=max(t[j],math.exp(-9*(j-a)/fps))
        (folder/'拍で脈動.setting').write_text(bake(apply(template('拍で脈動'),{'AutoBeat':0}),{'Beat':t}),'utf8')
