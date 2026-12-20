"""Read the first singing part, keep tempo changes and source note spans."""
import io,json,struct,zipfile,re,xml.etree.ElementTree as ET
from pathlib import Path
from score import fit,read
def midi(data):
    s=io.BytesIO(data)
    if s.read(4)!=b'MThd':raise ValueError('MIDI')
    size,fmt,count,ppq=struct.unpack('>IHHH',s.read(10));s.seek(8+size)
    if ppq&32768 or fmt>1:raise ValueError('PPQ SMF 0/1 only')
    tempo=[];parts=[];words=[]
    for track in range(count):
        if s.read(4)!=b'MTrk':raise ValueError('MTrk')
        length=int.from_bytes(s.read(4),'big');b=io.BytesIO(s.read(length))
        def var():
            n=0
            for _ in range(4):
                a=b.read(1)[0];n=128*n+(a&127)
                if a<128:return n
            raise ValueError('VLQ')
        t=0;last=0;notes=[];on={}
        while b.tell()<length:
            t+=var();v=b.read(1)[0]
            if v<128:v=last;b.seek(-1,1)
            if v==255:
                k=b.read(1)[0];a=b.read(var())
                if k==81:tempo.append((t,60000000/int.from_bytes(a,'big')))
                if k==5:
                    try:ly=a.decode('utf8')
                    except UnicodeDecodeError:ly=a.decode('cp932','replace')
                    words.append((t,ly.strip()))
            elif v in (240,247):b.read(var())
            else:
                last=v;kind=v>>4;ch=v%16;k=b.read(1)[0]
                vel=0 if kind in (12,13) else b.read(1)[0]
                if kind==9 and vel:on[ch,k]=t
                elif kind in (8,9) and (ch,k) in on:
                    a=on.pop((ch,k));notes.append([a,t-a,k,''])
        if notes:parts.append(sorted(notes))
    if not parts:raise ValueError('ノートなし')
    words=dict(words)
    notes=max(parts,key=lambda part:sum(n[0] in words for n in part))
    for n in notes:n[-1]=words.get(n[0],'ー')
    return ppq,tempo,notes
def load(p,fps):
    ext=Path(p).suffix.lower();ppq=480;tempo=[];notes=[]
    if ext in ['.mid','.midi']:ppq,tempo,notes=midi(Path(p).read_bytes())
    elif ext=='.ust':
        pos=0
        for b in re.split(r'\[#.*?\]',read(p)):
            a=dict(l.split('=',1) for l in b.splitlines() if '=' in l)
            if a.get('Tempo'):tempo.append((pos,float(a['Tempo'])))
            if 'Length' in a:
                d=int(a['Length'])
                if a.get('Lyric','R').upper()!='R':notes.append([pos,d,int(a['NoteNum']),a['Lyric']])
                pos+=d
    elif ext=='.svp':
        j=json.loads(read(p).rstrip('\0\r\n '));ppq=705600000
        tempo=[(a['position'],a['bpm']) for a in j['time']['tempo']]
        groups={g['uuid']:g for g in j.get('library',[])}
        for t in j['tracks']:
            for ref,g in [(t.get('mainRef',{}),t['mainGroup'])]+[(r,groups[r['groupID']]) for r in t.get('groups',[]) if r['groupID'] in groups]:
                notes.extend([a['onset']+ref.get('blickOffset',0),a['duration'],a['pitch']+ref.get('pitchOffset',0),a['lyrics']] for a in g['notes'])
            if notes:break
    elif ext=='.vpr':
        with zipfile.ZipFile(p) as z:j=json.loads(z.read(next(n for n in z.namelist() if n.lower().endswith('sequence.json'))).decode('utf-8-sig'))
        tempo=[(a['pos'],a['value']/100) for a in j['masterTrack']['tempo']['events']]
        for t in j['tracks']:
            for part in t.get('parts',[]):
                notes.extend([part['pos']+a['pos'],a['duration'],a['number'],a['lyric']] for a in part.get('notes',[]))
            if notes:break
    elif ext=='.vsqx':
        root=ET.fromstring(Path(p).read_bytes())
        for n in root.iter():n.tag=n.tag.split('}')[-1]
        def get(x,names,d=0):
            return next((x.findtext(k) for k in names.split() if x.findtext(k)!=None),d)
        m=root.find('masterTrack');ppq=int(get(m,'resolution',480))
        sig=m.find('timeSig');pre=int(get(m,'preMeasure'))*ppq*int(get(sig,'nu nume',4))*4/int(get(sig,'de denomi',4)) if sig is not None else 0
        tempo=[(int(get(a,'t posTick')),int(get(a,'v bpm'))/100) for a in m.findall('tempo')]
        for t in root.findall('vsTrack'):
            for part in t.findall('vsPart')+t.findall('musicalPart'):
                for a in part.findall('note'):notes.append([int(get(part,'t posTick'))+int(get(a,'t posTick')),int(get(a,'dur durTick')),int(get(a,'n noteNum')),get(a,'y lyric','ー')])
            if notes:break
    else:raise ValueError('未対応の形式です')
    if not notes:raise ValueError('ノートなし')
    tempos=sorted(dict([(0,120)]+tempo).items())
    def sec(x):
        return sum((min(x,r)-l)*60/b/ppq for (l,b),(r,_) in zip(tempos,tempos[1:]+[(x,0)]) if l<x)
    origin=sec(pre) if ext=='.vsqx' else 0
    frame=lambda a:max(0,round((sec(a)-origin)*fps))
    out=[];rows=[]
    for a,d,key,ly in sorted(notes):
        start=frame(a);dur=max(1,frame(a+d)-start)
        ly=ly.strip() if ly.strip() not in ('','-','+') else 'ー'
        out.append([start,dur,int(key)])
        rows.append(fit(dict(original=ly,reading=ly,start=start,frames=dur,ruby='',pitch=key)))
    return dict(title='月影',fps=fps,bpm=tempos[0][1],beats=sorted(set(frame(i*ppq) for i in range(int(max(a+d for a,d,*_ in notes)/ppq)+2))),notes=out,rows=rows)
