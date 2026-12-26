from polish import *
import zipfile,hashlib,sys,io
from kit.strokes import draw
here=Path(__file__).resolve().parent
prefix='Support/TSUKIKAGE/'
version='5.5.3'
core=('基本・歌詞と読み',)+classic
kit_names=('audio.py','batch.lua','fairlight.lua','markers.lua','moon.py','notes.py','place.lua','score.py','strokes.py','timeline.py')
index="""I01 歌詞時刻の取り込み import
I02 字幕トラック用歌詞
I03 マーカーとタップ markers.lua
I04 モーラの自動割付 retime
I05 歌声合成とMIDI import
I06 歌声と歌詞の整列 align
I08 音反応の駆動源 audio
I09 選択タイトルの一括処理 batch.lua
I11 チャプターと歌詞 chapters
I12 推奨書体と欠字点検 font
I14 タイムライン一括配置 timeline
K04 スクロール歌詞一覧
K08 音程ガイド
K10 弾む目印
K11 歌い出しと間奏
O01 かな入力と変換
O02 メッセージ画面
O04 乱字から確定
O08 クレジットと終了画面
Z01 紙片のコラージュ
Z02 かすれと紙の質感
Z04 筆順で描く
Z05 デジタルの乱れ
Z10 文字で映像を抜く
Z11 行の切り替え
N01 一句ずつ大表示
N02 意味で動く語
N03 立体押し出し
N04 光の帯
N05 ネオン点灯
N06 断片の集合と分解
N07 曲線に沿って流れる
N08 二段階リリックモーション
N09 手描き風の揺らぎ
N10 語を渡るカメラ
N12 液状モーフィング
Y01 周波数バーと波形
Y02 拍で脈動
K09 割注
O05 電光掲示板
O07 漫画のコマ割り
N13 近接反応
Z08 文字絵
Z12 背景の色調
Z14 差分切り替え
Z15 合唱の立ち絵とパート
Z17 写真の額とコラージュ"""
index+='\n'+'\n'.join(k+' '+name for k,name in catalog.items())
def create(k,name):
    if k in catalog:return make_lyric(k)
    if name=='一字ずつ':return cards()
    if k=='Z08':return verse_ink()
    if k in added:return added[k]()
    if k in modes:return modes[k]()
    if name=='追い色':return tracking()
    if name in core:return extend(name)
    if k in 'Z02 Z11 Y02'.split():return effect(k)
    if k=='Y01':return backdrop(k)
    if k=='Z04':
        g=Graph(light=True);g.hide('Original');g.num('Brush','筆幅',.012,.002,.042);return g
    if k=='O01':return ime()
    if k in 'K04 K08 K11 O02 O08 N01 N10 N12 I02'.split():return screen(k)
    return motion(k)
def make(inputs=None):
    if inputs is None:
        from privacy import check_source
        inputs=check_source(root)
    files={};info={};sha={};inventory=['ID\t名称\t種別\t参照']
    for k,name,*tool in [(f'T{i:02}',v) for i,v in enumerate(core,1)]+[a.split() for a in index.splitlines()]:
        if tool:
            inventory.append('\t'.join([k,name,'Support',tool[0]]));continue
        g=improve(create(k,name),name)
        split_accents(g,name)
        path=f'Edit/{g.cat}/月影/{name}.setting'
        if name not in core and 'Echo' not in g.nodes:
            g.controls=[c.replace('副題・残像の色','アクセント色') for c in g.controls]
        s=g.render()
        if k=='Z04':s=draw(s,'月')
        if k=='I02':s=s.replace('TSUKIKAGE = MacroOperator','Template = MacroOperator')
        files[path]=s.encode()
        sha[path]=hashlib.sha256(files[path]).hexdigest()
        inventory.append('\t'.join([k,name,g.cat,path]))
        info[path]={'id':k,'name':name,'controls':s.count(' = InstanceInput '),'expressions':s.count('Expression = ')}
    assert len(files)==53 and len(inventory)==64
    def put(k,v):
        files[prefix+k]=v if isinstance(v,bytes) else (v if isinstance(v,str) else json.dumps(v,ensure_ascii=False,indent=2)).encode()
    totals=[sum(key.startswith('Edit/'+a+'/') for key in files) for a in ('Titles','Effects','Transitions')]
    assert totals==[43,8,2],totals
    put('Studio.json',dict(version=version,paths=list(info),entries=info,tools=10,native_titles=totals[0],effects=totals[1],transitions=totals[2]))
    put('Index.tsv','\ufeff'+'\n'.join(inventory)+'\n');put('Reports/TitleHashes.json',sha)
    for filename in ('Pulse.wav','song.json','lyrics.srt'):
        put('Demo/'+filename,inputs['demo/'+filename])
    for filename in kit_names:
        item=here/'kit'/filename
        put('kit/'+filename,inputs['studio/kit/'+filename])
        if item.suffix=='.lua' and item.stem!='place':
            put('kit/'+item.stem+'-console.txt',' '.join(x.strip() for x in item.read_text('utf8').splitlines() if not x.strip().startswith('--')))
    put('README.txt',inputs['studio/guide.md'])
    put('LICENSE.txt',inputs['LICENSE'])
    return files

def release(target):
    from audit import verify
    from verify import check
    from privacy import check_source
    if target.suffix.lower()!='.drfx':
        raise ValueError('Output file must have a .drfx extension')
    files=make(check_source(root))
    stats=verify(files)
    files[prefix+'Reports/Validation.json']=json.dumps(stats,ensure_ascii=False,indent=2).encode()
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,'w') as z:
        for name,data in files.items():
            item=zipfile.ZipInfo(name,(1980,1,1,0,0,0))
            item.create_system=0
            z.writestr(item,data,zipfile.ZIP_DEFLATED,6)
    raw=buf.getvalue()
    check(io.BytesIO(raw))
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_bytes(raw)
    print('SHA-256',hashlib.sha256(raw).hexdigest())

if __name__=='__main__':
    if not __debug__: raise SystemExit('Run without optimization')
    release(Path(sys.argv[1]) if len(sys.argv)>1 else root/'work/TSUKIKAGE.drfx')
