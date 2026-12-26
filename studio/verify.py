from pathlib import Path
from hashlib import sha256
from collections import Counter
import os,zipfile,json,re,math,struct
root=Path(__file__).resolve().parents[1]
p='Support/TSUKIKAGE/'
name='TSUKIKAGE.drfx'
import sys
from privacy import check_container
def digest(b):return sha256(b).hexdigest()
def check_colors(text):
    nodes=dict(re.findall(r'^      (\w+) = (\w+ \{\n.*?^      \},\n)',text,re.M|re.S))
    swatches={'TKPen','TKVoice','InkRead','InkRuby','InkB','InkCheck','InkTrailText',
              'ReplyText','Touch','PartText','Ivory','Brass','ASCIIInk'}
    if 'Echo' in nodes:swatches.add('InkEcho')
    # Only the dedicated highlight and proximity swatches can change the white fill.
    active={'Touch'}
    if 'Main01' in nodes or 'Sweep1' in nodes:active.add('TKVoice')
    def initial(key,channel):
        return int(channel=='Green') if key in active else 1
    # Check both the internal tool and the exposed reset value in the Inspector.
    if 'Main01' in nodes:
        assert 'Source = "Emphasis", Name = "親字の強調", Default = 1,' in text
        assert 'Emphasis = Input { Value = 1,' in nodes['TKVoice']
        assert re.search(r'Emphasis = \{ [^\n]+ INP_Default = 1,',nodes['TKVoice'])
    for key in swatches.intersection(nodes):
        for channel in ('Red','Green','Blue'):
            field=channel+'1' if key in ('TKPen','TKVoice') else 'TopLeft'+channel
            value=re.search(r'^          '+field+r' = Input \{ Value = ([\d.]+),',nodes[key],re.M)
            assert value and float(value[1])==initial(key,channel),(key,field)
    colors=re.findall(r'InstanceInput \{ SourceOp = "(\w+)", Source = "((?:TopLeft)?(?:Red|Green|Blue)1?)", ([^\n]+)',text)
    by_input={}
    for key,field,description in colors:
        by_input.setdefault(key,[]).append(field)
        value=re.search(r'^          '+field+r' = Input \{ Value = ([\d.]+),',nodes[key],re.M)
        reset=re.search(r'Default = ([\d.]+),',description)
        assert reset and value and float(reset[1])==float(value[1]),(key,field)
    for key,fields in by_input.items():
        expected=['Red1','Green1','Blue1'] if key in ('TKPen','TKVoice') else ['TopLeftRed','TopLeftGreen','TopLeftBlue']
        assert sorted(fields)==sorted(expected),(key,fields)
    # Include non-exposed colors such as the individual shadow layers.
    black={'InkEdge','InkOuter','InkGuard','ChatEdge','PaperEdge','FrameEdge','BackShade','Night',
           'ASCIIPaper','CardStock'}
    green={'InkArt','InkHorizon','InkGuide','InkDecor','DriftInk','MarkInk','Elapsed','PartInk','Touch','Verso'}
    if 'Echo' not in nodes:green.add('InkEcho')
    for key,body in nodes.items():
        values=dict(re.findall(r'^          (\w+) = Input \{ Value = ([-\d.]+),',body,re.M))
        for red in values:
            if not re.fullmatch(r'(?:TopLeft)?Red[1-8]?',red):continue
            rgb=tuple(float(values[red.replace('Red',c)]) for c in ('Red','Green','Blue'))
            assert rgb in ((0,0,0),(1,1,1),(0,1,0)),(key,red,rgb)
            if key in black or (key.startswith('Main') and red in ('Red4','Red5','Red6','Red7','Red8')):
                assert rgb==(0,0,0),(key,red,rgb)
            if key in green:assert rgb==(0,1,0),(key,red,rgb)
        if not body.startswith('TextPlus '):continue
        for channel in ('Red1','Green1','Blue1'):
            field=re.search(r'^          '+channel+r' = Input \{ (.*?), \},',body,re.M)
            assert field is not None,(key,channel)
            if field[1].startswith('Value = '):
                assert float(field[1][8:])==initial(key,channel[:-1]),(key,channel)
    count=sum(body.startswith('TextPlus ') for body in nodes.values())
    assert count==text.count(' = TextPlus {')
    return count,len(by_input)


def check(file):
    with zipfile.ZipFile(file) as z:
        assert z.testzip() is None
        check_container(z)
        keys=set(z.namelist())
        assert len(keys)==len(z.infolist())==75
        doc=json.loads(z.read(p+'Studio.json'))
        assert doc['version']=='5.5.3' and (doc['native_titles'],doc['effects'],doc['transitions'],doc['tools'])==(43,8,2,10)
        table=[line.split('\t') for line in z.read(p+'Index.tsv').decode('utf-8-sig').splitlines()[1:]]
        assert len(table)==len({r[1] for r in table})==63
        counts=Counter(r[2] for r in table)
        assert counts=={'Titles':43,'Effects':8,'Transitions':2,'Support':10}
        titles={k for k in keys if k.endswith('.setting')}
        assert not any('背景・' in k for k in keys)
        assert not any(Path(k).suffix.lower() in {'.png','.exr','.bmp','.svg','.gif','.jpg','.tga','.tiff','.mov','.mp4','.cube','.jpeg','.webp'} for k in keys)
        assert set(doc['entries'])==titles==set(doc['paths'])=={r[3] for r in table if r[2]!='Support'}
        assert all(doc['entries'][k]['name']==Path(k).stem for k in titles)
        assert {k:digest(z.read(k)) for k in titles}==json.loads(z.read(p+'Reports/TitleHashes.json'))
        assert len({r[0] for r in table})==63
        expected={p+v for v in ('LICENSE.txt','Studio.json','Index.tsv','Reports/TitleHashes.json','Reports/Validation.json','README.txt','Demo/Pulse.wav','Demo/song.json','Demo/lyrics.srt')}
        kit={'audio.py','batch.lua','fairlight.lua','markers.lua','moon.py','notes.py','place.lua','score.py','strokes.py','timeline.py'}
        expected.update(p+'kit/'+v for v in kit|{'markers-console.txt','fairlight-console.txt','batch-console.txt'})
        assert keys==titles|expected
        from repository import source_files
        source=source_files(root)
        for v in kit:
            assert source['studio/kit/'+v]==z.read(p+'kit/'+v)
            if v.endswith('.lua') and v!='place.lua':
                lines=source['studio/kit/'+v].decode('utf8').splitlines()
                text=' '.join(a.strip() for a in lines if not a.strip().startswith('--'))
                assert text.encode()==z.read(p+'kit/'+v[:-4]+'-console.txt')
        for v in ('Pulse.wav','song.json','lyrics.srt'):
            assert source['demo/'+v]==z.read(p+'Demo/'+v)
        assert source['studio/guide.md']==z.read(p+'README.txt')
        assert source['LICENSE']==z.read(p+'LICENSE.txt')
        assert source['LICENSE'].startswith(b'MIT License') and doc['version'].encode() in source['studio/guide.md']
        credits=z.read('Edit/Titles/月影/クレジットと終了画面.setting').decode()
        assert credits.count(r'歌唱　Ａ\n作詞　Ｂ\n作曲　Ｃ\n映像　Ｄ')==2
        node_count=color_count=0
        for k in titles:
            s=z.read(k).decode()
            nodes,colors=check_colors(s)
            node_count+=nodes
            color_count+=colors
            assert re.search(r'\b(Loader|Saver|MediaIn|MediaOut|FileLUT|OFX|Fuse\.) *\{',s) is None
            assert not re.search(r'(?:[A-Z]:[/\\]|\.cube|\.png|\.wav|\.exe|\.py\b|io\.open|dofile\(|os\.execute|https?://)',s)
            if 'Source = "ShowRuby"' in s:
                assert 'ShowKana = Input { Value = 0,' in s
                assert ('ShowRuby = Input { Value = '+('1' if Path(k).stem=='基本・歌詞と読み' else '0')+',') in s
                assert 'SourceOp = "InkRuby", Source = "TopLeftRed"' in s
        assert (node_count,color_count)==(1133,252),(node_count,color_count)
        print('Text+ nodes',node_count,'Inspector color groups',color_count)
        report=json.loads(z.read(p+'Reports/Validation.json'))
        assert set(report)=={Path(k).stem for k in titles}
        print('CRC and contents OK',len(keys),counts,'Lua',sum(report.values()))
        assert sum(report.values())==978696
    # All atlas indices must survive float16 quantization. Check order across row boundaries.
    count=0
    for cols in (28,55,56,112,192):
        rows=math.floor(cols*9/16+.5)
        for q in range(1,33):
            for shift in (0,5,31):
                for row in (0,rows//2,rows-1):
                    for col in (0,1,cols//2,cols-1):
                        n=(row*cols+col+shift)%q
                        x=(col+.5)/cols
                        y=1-(row+.5)/rows
                        i4=math.floor(x*cols)+(rows-1-math.floor(y*rows))*cols+shift
                        alpha=struct.unpack('e',struct.pack('e',(i4-math.floor(i4/q)*q+.5)/32))[0]
                        assert math.floor(alpha*32)==n
                        assert 0<((n%8)+.5)/8<1 and 0<(3-n//8+.5)/4<1
                        count+=1
    print('Atlas',count,'OK')

if __name__=='__main__':
    if not __debug__: raise SystemExit('Run without optimization')
    path=Path(sys.argv[1]) if len(sys.argv)>1 else root/'work/TSUKIKAGE.drfx'
    check(path)
    if any((path.parent/doc).exists() for doc in ('ASSETS.md','AGENTS.md')):
        from privacy import check_docs
        check_docs(path.parent)
        ledger=(path.parent/'ASSETS.md').read_text('utf8')
        assert digest(path.read_bytes()) in ledger and '全63件' in ledger and 'MIT' in ledger
        with zipfile.ZipFile(path) as z:
            assert json.loads(z.read(p+'Studio.json'))['version'] in ledger
            for row in z.read(p+'Index.tsv').decode('utf-8-sig').splitlines()[1:]:
                assert ledger.count('| '+row.split('\t')[1]+' |')==1
        print('Ledger and production rules OK')
    print('SHA-256',digest(path.read_bytes()))
