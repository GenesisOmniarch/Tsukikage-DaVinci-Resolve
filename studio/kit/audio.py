"""Bake PCM audio or song beat positions as self-contained Fusion splines."""
import re,math
from pathlib import Path
from score import save,fit,units
def wav(path):
    import numpy as np
    from scipy.io import wavfile
    rate,x=wavfile.read(path)
    y=x.astype(float)/(max(1,np.iinfo(x.dtype).max) if x.dtype.kind in 'ui' else 1)
    if x.dtype.kind=='u':y=y*2-1
    if y.ndim==2:y=y.mean(axis=1)
    if not y.size:raise ValueError('音声が空です')
    return rate,np.nan_to_num(y)
def analyse(path,fps):
    import numpy as np
    rate,y=wav(path);size=max(512,round(rate*.078))
    grid=np.geomspace(35,min(16000,rate*.485),17)
    freq=np.fft.rfftfreq(size,1/rate)
    bins=np.searchsorted(freq,grid)
    wind=np.hanning(size)
    audio=np.pad(y,(size//2,size))
    spectrum=[];wave=[]
    for f in range(math.ceil(len(y)*fps/rate)):
        pos=round(f*rate/fps)
        mag=np.abs(np.fft.rfft(audio[pos:pos+size]*wind))
        spectrum.append([np.linalg.norm(mag[a:max(b,a+1)]) for a,b in zip(bins,bins[1:])])
        wave.append(audio[pos+size//2:pos+size//2+16*max(1,rate//8000):max(1,rate//8000)])
    sp=np.array(spectrum);w=np.array(wave)
    energy=np.linalg.norm(sp[:,:5],axis=1)
    diff=np.maximum(0,np.diff(sp,axis=0)).sum(axis=1)
    diff-=diff.mean() if len(diff) else 0
    lags=range(max(1,round(fps*60/185)),min(round(fps*60/65)+1,len(diff)//2))
    bpm=round(fps*60/max(lags,key=lambda k:np.dot(diff[k:],diff[:-k])),2) if lags and diff.any() else None
    def env(x):
        z=np.clip(x/max(1e-7,np.percentile(x,98),x.max()*.25),0,1)**.64
        for i in range(1,len(z)):z[i]=np.maximum(z[i],z[i-1]*math.exp(-1/(.125*fps)))
        return z
    return env(sp),w/max(1e-7,np.max(abs(w))),env(energy),bpm,grid
def bake(src,curves):
    nodes=''
    for k,values in curves.items():
        if not len(values):raise ValueError('空の曲線')
        keys=',\n'.join('          [%d] = { %.6f, Flags = { Linear = true } }'%(i,x) for i,x in enumerate(values))
        src,count=re.subn('^          '+k+r' = Input .*$',f'          {k} = Input {{ SourceOp = "Curve{k}", Source = "Value", }},',src,flags=re.M)
        if count!=1:raise KeyError(k)
        nodes+=f'      Curve{k} = BezierSpline {{\n        KeyFrames = {{\n'+keys+'\n        },\n      },\n'
    return src.replace('      },\n    },\n  },\n}\n',nodes+'      },\n    },\n  },\n}\n')
def extract_audio(path,folder,fps,template,auto):
    folder=Path(folder);folder.mkdir(exist_ok=True,parents=True)
    sp,w,b,bpm,f=analyse(path,fps)
    save(folder/'analysis.json',dict(fps=fps,frames=len(b),estimated_bpm=bpm,edges_Hz=list(f)))
    bands={f'Band{i+1}':sp[:,i] for i in range(16)}
    bands.update({f'Wave{i+1}':w[:,i] for i in range(16)})
    for name,k,curves in [('周波数バーと波形','PreviewBeat',bands),('拍で脈動','AutoBeat',{'Beat':b})]:
        src=auto(template(name),{k:0,'Rate':fps})
        (folder/(name+'.setting')).write_text(bake(src,curves),'utf8')
def align_pauses(path,song):
    """Align isolated vocal phrases separated by rests. Never infer missing lyrics."""
    import wave,array,sys
    with wave.open(str(path),'rb') as src:
        rate=src.getframerate()
        channels=src.getnchannels()
        if src.getsampwidth()!=2 or channels not in (1,2):
            raise ValueError('区間検出は16bit PCM WAV（モノ／ステレオ）用です')
        step=max(1,round(rate*.01))
        rms=[]
        while True:
            values=array.array('h',src.readframes(step))
            if not values:break
            if sys.byteorder!='little':values.byteswap()
            rms.append(math.sqrt(sum(a*a for a in values)/len(values)))
    peak=max(rms,default=0)
    if peak<24:raise ValueError('音量不足で区間を特定できません')
    gate=max(16,peak*.029)
    blocks=[]
    for i,v in enumerate(rms):
        if v<gate:continue
        if not blocks or (i-blocks[-1][1])*step/rate>=.27:blocks.append([i,i+1])
        else:blocks[-1][1]=i+1
    runs=[(a,b) for a,b in blocks if (b-a)*step/rate>=.085]
    if len(runs)!=len(song['rows']):
        raise ValueError(f"発声区間 {len(runs)} と歌詞行数 {len(song['rows'])} が一致しません。無伴奏で行ごとに間を空けてください")
    f=song['fps']
    for (a,b),r in zip(runs,song['rows']):
        start=max(0,math.floor((a-3)*step*f/rate))
        end=math.ceil(min(b+5,len(rms))*step*f/rate)
        r.update(start=start,frames=end-start,anchors=[])
        fit(r,force=True)
    song['alignment']='isolated-phrases'
    return song

def separated_audio(path):
    # The external tool uses the input stem to name its output directory.
    import shutil,subprocess,sys,tempfile
    with tempfile.TemporaryDirectory(prefix='tsukikage-') as temp:
        stage=Path(temp)
        shutil.copyfile(path,stage/'mix.wav')
        subprocess.run([sys.executable,'-m','demucs','--two-stems','vocals','-n','htdemucs',
                        '-o','parts','mix.wav'],check=True,cwd=stage)
        return wav(stage/'parts'/'htdemucs'/'mix'/'vocals.wav')


def align(path,song,model,separate):
    """Detect phrase boundaries, or use the supplied local model."""
    if not model:
        if separate:raise ValueError("分離にはモデルを指定してください")
        return align_pauses(path,song)
    if not Path(model).is_file():raise FileNotFoundError('音声モデルを確認してください')
    from scipy.signal import resample_poly
    import stable_whisper
    rate,y=separated_audio(path) if separate else wav(path)
    x=resample_poly(y,16000,rate).astype('float32')
    rows=song['rows'];fps=song['fps']
    text='\n'.join(r.get('reading') or r['original'] for r in rows)
    engine=stable_whisper.load_model(str(model),device='cpu')
    result=engine.align(x,text,language='ja',original_split=True,regroup=False)
    if not result or len(result.segments)!=len(rows):raise ValueError('行数不一致、手動補正が必要です')
    for line,(r,seg) in enumerate(zip(rows,result.segments),1):
        start=round(seg.start*fps);a=[];s=''
        for word in seg.words:
            a.append([len(units(s)),round(word.start*fps)-start]);s+=word.word
        if len(units(s))!=len(units(r.get('reading') or r['original'])):raise ValueError(f'歌唱と読みを照合してください（{line}行目）')
        r.update(start=start,frames=round(seg.end*fps)-start,anchors=a)
        fit(r,force=True)
    return song

