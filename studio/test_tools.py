from pathlib import Path
import sys,json,zipfile,struct,xml.etree.ElementTree as ET
from build import root,prefix
import tempfile,subprocess
from verify import check
from audit import run

def run_tests(bundle):
    check(bundle)
    (root/'work').mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=root/'work') as temp:
        out=Path(temp)
        if out.resolve().parent!=(root/'work').resolve():raise RuntimeError('Test directory')
        with zipfile.ZipFile(bundle) as archive:archive.extractall(out)
        kit=out/prefix/'kit'
        sys.path.insert(0,str(kit))
        try: check_tools(out,kit)
        finally: sys.path.remove(str(kit))

def check_tools(out,kit):
    from score import ingest,save
    from timeline import prepare,template,apply
    from audio import extract_audio,separated_audio
    from moon import preset
    from strokes import draw
    folder=out/'tests'
    folder.mkdir(parents=True,exist_ok=True)
    cases={'srt':'1\n00:00:01,000 --> 00:00:04,000\nきょう、まった。','vtt':'WEBVTT\n\n00:01.000 --> 00:04.000\nきょう、まった。','ass':r'Dialogue: 0,0:00:01.00,0:00:04.00,Default,,0,0,0,,{\k100}きょう、{\kf200}まった。','lrc':'[00:01.00]<00:01.00>きょう、<00:02.00>まった。<00:04.00>','tsv':'30\tきょう、まった。'}
    for ext,s in cases.items():
        p=folder/('test.'+ext);p.write_text(s,'utf8');r=ingest(p)['rows'][0]
        assert (r['start'],r['frames'],len(r['starts']))==(30,90,5),r
        if ext in ('ass','lrc'):assert r['starts'][2]==30,r
    p.write_text('30\n120','utf8');lyrics=folder/'歌詞.txt';lyrics.write_text('きょう\nあした','utf8');assert len(ingest(p,lyrics=lyrics)['rows'])==2
    p=folder/'plain.lrc';p.write_text('[offset:+100]\n[00:00.00][00:04.00]きょう\n[00:08.00]あした','utf8')
    assert [r['start'] for r in ingest(p,bpm=120)['rows']]==[3,123,243]
    a=folder/'note.ust';a.write_text('[#SETTING]\nTempo=120\n[#0000]\nLength=480\nNoteNum=60\nLyric=あ','cp932')
    b=folder/'note.vsqx';b.write_text('<vsq4><masterTrack><resolution>480</resolution></masterTrack><vsTrack><vsPart><note><t>0</t><dur>480</dur><n>60</n><y>あ</y></note></vsPart></vsTrack></vsq4>','utf8')
    c=folder/'note.svp';save(c,{'time':{'tempo':[]},'tracks':[{'mainGroup':{'notes':[{'onset':0,'duration':705600000,'pitch':60,'lyrics':'あ'}]}}]})
    d=folder/'note.vpr'
    with zipfile.ZipFile(d,'w') as z:z.writestr('Project/sequence.json',json.dumps({'masterTrack':{'tempo':{'events':[]}},'tracks':[{'parts':[{'pos':0,'notes':[dict(pos=0,duration=480,number=60,lyric='あ')]}]}]}))
    e=folder/'note.mid';body=b'\0\xff\x05\x03'+'あ'.encode()+b'\0\x90\x3c\x7f\x83\x60\x80\x3c\0\0\xff\x2f\0'
    e.write_bytes(b'MThd'+struct.pack('>IHHH',6,0,1,480)+b'MTrk'+struct.pack('>I',len(body))+body)
    for path in (a,b,c,d,e):
        song=ingest(path);assert song['notes']==[[0,15,60]] and song['rows'][0]['reading']=='あ'
    print('Input OK')
    demo=out/prefix/'Demo';song=json.loads((demo/'song.json').read_bytes())
    prepare(song,folder,'二段階リリックモーション')
    exported=ET.parse(folder/'Lyrics.fcpxml')
    assert len(exported.findall('.//title'))==8
    styled=exported.findall('.//text-style-def/text-style')
    assert len(styled)==8 and all(v.attrib.get('fontColor')=='1 1 1 1' for v in styled)
    for f in list(folder.glob('*.comp'))+list(folder.glob('*.setting')):
        run("local function id(x) return x end local e=setmetatable({ordered=function() return id end},{__index=function() return id end}) local f=assert(loadstring('return '..[====["+f.read_text('utf8')+"]====])) setfenv(f,e) local s=f() assert(s.Tools) return 'ok'")
    for f in list(kit.glob('*-console.txt'))+[folder/'place-console.txt']:run('assert(loadstring([====['+f.read_text('utf8')+"]====])) return 'ok'")
    extract_audio(demo/'Pulse.wav',folder,30,template,apply)
    for n,count in [('周波数バーと波形',32),('拍で脈動',1)]:
        s=(folder/(n+'.setting')).read_text('utf8');assert s.count('= BezierSpline {')==count and s.count('[719]')==count
    assert ingest(p)['title']=='月影' and ingest(e)['title']=='月影'
    def cli(*args):
        subprocess.run([sys.executable,'-B','-X','utf8',str(kit/'moon.py'),*args],check=True)
    cli('import',demo/'lyrics.srt',folder/'music.json','--song-title','星をひとつ')
    assert json.loads((folder/'music.json').read_bytes())['title']=='星をひとつ'
    cli('import',demo/'lyrics.srt',folder/'plain.json')
    assert json.loads((folder/'plain.json').read_bytes())['title']=='月影'
    import os
    font=Path(os.environ.get('TSUKIKAGE_FONT') or Path(os.environ['WINDIR'])/'Fonts/yumin.ttf')
    cli('font',folder/'plain.json',folder/'report.json','--font',font)
    label=json.loads((folder/'report.json').read_bytes())['font']
    assert label and not any(c in label for c in ('/',chr(92),':'))
    # Exercise the CLI error path with a neutral synthetic marker.
    token='SAMPLE_LYRIC_42'
    broken={'fps':24,'title':'A','rows':[dict(original=token,frames=0,start=24)]}
    save(folder/'example.json',broken)
    result=subprocess.run([sys.executable,'-B','-X','utf8',str(kit/'moon.py'),'retime',
                           str(folder/'example.json'),str(folder/'revised.json')],capture_output=True)
    assert result.returncode!=0 and token.encode() not in result.stderr
    assert b'Traceback' not in result.stderr and str(folder).encode() not in result.stderr
    # Test file naming and cleanup without invoking Demucs or loading a model.
    from unittest.mock import patch
    from shutil import copyfile
    def fake_separation(args,*,check,cwd):
        assert args[-1]=='mix.wav' and check and (cwd/'mix.wav').is_file()
        destination=cwd/'parts'/'htdemucs'/'mix'
        destination.mkdir(parents=True)
        copyfile(cwd/'mix.wav',destination/'vocals.wav')
    with patch('subprocess.run',side_effect=fake_separation) as command:
        assert len(separated_audio(demo/'Pulse.wav')[1])>0
        assert not command.call_args.kwargs['cwd'].exists()
    print('Input metadata, CLI diagnostics and isolated temporary files OK')
    gen=apply(template('一字ずつ'),{'TKPen.Red1':.3,'TKPen.Font':'Yu Gothic'})
    assert preset(gen)['TKPen.Red1']==.3 and preset(gen)['TKPen.Font']=='Yu Gothic'
    s=draw(template('筆順で描く'),'月日しくい');assert s.count('= PolylineMask')==12
    print('Audio, FCPXML, Lua, settings, preset, stroke OK')

if __name__=='__main__':
    if not __debug__: raise SystemExit('Run without optimization')
    run_tests(Path(sys.argv[1]).resolve() if len(sys.argv)>1 else root/'work/TSUKIKAGE.drfx')
