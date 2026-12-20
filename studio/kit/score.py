"""月影 • UTF-8 lyric formats, marker taps and frame-accurate singing scores."""
import html, json, re, unicodedata, bisect
from pathlib import Path

small='ゃゅょぁぃぅぇぉゎゕゖャュョァィゥェォヮヵヶ'
marks='、。！？「」…，．,.!?　 '
def units(s):
    a=[]
    for i,c in enumerate(unicodedata.normalize('NFC',s),1):
        if c in small and a:a[-1][0]+=c
        elif c in marks or c.isspace():
            if a:a[-1][2]+=.75 if c in '。！？.!?' else .38
        else:a.append([c,i,.68 if c in 'っッ' else 1.32 if c=='ー' else .92 if c in 'んン' else 1.])
    return a
def fit(row,beats=(),force=False):
    s=row['original']
    where='（開始 '+str(row.get('start',0))+'F）'
    u=units(row.get('reading') or s)
    n=len(u); span=row['frames']
    if span<1:raise ValueError('不正な尺'+where)
    if not n:
        row.update(starts=[],parents=[]);return row
    if not row.get('parents'):
        ids=[a[1] for a in units(s)] or [1]
        row['parents']=[ids[int(j*len(ids)/n)] for j in range(n)]
    if len(row['parents'])!=n or any(not 1<=i<=len(s) for i in row['parents']):raise ValueError('親字番号を確認'+where)
    if not force and row.get('starts'):
        if len(row['starts'])!=n or not 0<=row['starts'][0]<=row['starts'][-1]<span or any(a>=b for a,b in zip(row['starts'],row['starts'][1:])):raise ValueError('モーラ時刻を確認'+where)
        return row
    if n>span:raise ValueError('モーラ数より短い行'+where)
    anchors={0:0,**{int(i):int(f) for i,f in row.get('anchors',[]) if 0<=i<n},n:span}
    pairs=sorted(anchors.items())
    starts=[]
    for (i,l),(j,r) in zip(pairs,pairs[1:]):
        if l<0 or r-l<j-i:raise ValueError('行内の時刻が衝突'+where)
        w=sum(x[2] for x in u[i:j]);elapsed=0
        for k in range(i,j):
            t=round(l+(r-l)*elapsed/w)
            if beats and k!=i:
                a=t+row['start'];p=bisect.bisect_left(beats,a)
                b=min(beats[max(0,p-1):p+1],key=lambda b:abs(b-a))
                if abs(b-a)<=min(3,(r-l)/max(1,j-i)*.35):t=b-row['start']
            starts.append(min(r-j+k,max(starts[-1]+1 if starts else 0,t)))
            elapsed+=u[k][2]
    row['starts']=starts
    return row
def stamp(x):
    t=0
    for d in x.replace(',','.').split(':'):t=t*60+float(d)
    return t
def read(p):
    b=Path(p).read_bytes()
    try:return b.decode('utf-8-sig')
    except UnicodeDecodeError:return b.decode('cp932')
def ingest(p,fps=30,tail=3,bpm=0,lyrics=None):
    if Path(p).suffix.lower() in ('.vpr','.mid','.midi','.ust','.svp','.vsqx'):
        from notes import load
        return load(p,fps)
    data=read(p).replace('\r','').strip()
    ext=Path(p).suffix.lower()
    items=[]
    def add(t,end,s,anchors=None):
        s=unicodedata.normalize('NFC',html.unescape(re.sub('<[^>]*>','',s)).strip())
        items.append(dict(start=max(0,round(t*fps)),end=round(end*fps) if end is not None else None,original=s,anchors=anchors or []))
    if ext in ['.srt','.vtt']:
        for b in re.split(r'\n[ \t]*\n',data):
            m=re.search(r'([\d:.,]+)\s*-->\s*([\d:.,]+)[^\n]*\n([\s\S]+)',b)
            if m:add(stamp(m[1]),stamp(m[2]),m[3].replace('\n','　'))
    elif ext=='.ass':
        for line in data.splitlines():
            if not line.startswith('Dialogue:'):continue
            a=line.split(',',9);s=a[9].replace('\\N','　').replace('\\n','　');acc=0;anchors=[];out=''
            for token in re.split(r'(\{[^}]*\})',s):
                if token.startswith('{'):
                    m=re.search(r'\\[kK][of]?(\d+)',token)
                    if m:
                        anchors.append([len(units(out)),round(acc*fps/100)])
                        acc+=int(m[1])
                else:out+=token
            add(stamp(a[1]),stamp(a[2]),out,anchors)
    elif ext in ['.txt','.tsv','.csv']:
        lines=read(lyrics).splitlines() if lyrics else None
        marks=[line for line in data.splitlines() if line.strip()]
        if lines is not None and len(marks)!=len(lines):raise ValueError('歌詞とマーカーの行数が違います')
        for i,line in enumerate(marks):
            match=re.match(r'^(\d+)([,\t ]?)(.*)$',line)
            if not match:raise ValueError('マーカー時刻の形式を確認 '+str(i+1))
            f,_,s=match.groups()
            add(int(f)/fps,None,lines[i] if lines else s)
        if lines and len(lines)!=len(items):raise ValueError('歌詞とマーカーの行数が違います')
    elif ext=='.lrc':
        off=re.search(r'\[offset:\s*([+-]?\d+)\]',data,re.I);off=int(off[1])/1000 if off else 0
        for line in data.splitlines():
            ts=re.findall(r'\[(\d+:\d+(?:[.:]\d+)?)\]',line)
            if not ts:continue
            def sec(t):return stamp((t[:t.rfind(':')]+'.'+t.split(':')[-1] if t.count(':')==2 else t))
            body=line.rsplit(']',1)[-1];chunks=re.split(r'<(\d+:\d+(?:[.:]\d+)?)>',body)
            s=chunks[0];anchors=[];last=None
            for t,word in zip(chunks[1::2],chunks[2::2]):
                last=sec(t)-sec(ts[0]);anchors.append([len(units(s)),round(last*fps)]);s+=word
            for t in ts:
                x=sec(t)+off;add(x,x+last if last and not chunks[-1] else None,s,anchors)
    else:
        from notes import load
        return load(p,fps)
    items.sort(key=lambda a:a['start'])
    beats=[round(i*60*fps/bpm) for i in range(int((items[-1]['start']/fps+tail+60)*bpm/60)+1)] if bpm and items else []
    rows=[]
    for i,r in enumerate(items):
        if not r['original']:continue
        end=r.pop('end')
        if end is None:end=items[i+1]['start'] if i+1<len(items) else r['start']+round(tail*fps)
        r.update(id=f'line-{len(rows)+1:03}',frames=end-r['start'],reading='' if re.search('[一-龯々]',r['original']) else r['original'],ruby='')
        rows.append(fit(r,beats))
    if not rows:raise ValueError('時刻付きの歌詞が見つかりません')
    return dict(title='月影',fps=fps,bpm=bpm,beats=beats,rows=rows)
def fields(rows):
    def line(key):return '\n'.join(str(r.get(key,'')) for r in rows)
    def seq(key):return '\n'.join(' '.join(map(str,r[key])) for r in rows)
    return dict(Original=line('original'),Reading=line('reading'),Rubies=line('ruby'),LineStarts=' '.join(str(r['start']) for r in rows),MoraStarts=seq('starts'),Parents=seq('parents'))
def save(p,x):
    Path(p).write_text(json.dumps(x,ensure_ascii=False,indent=2,allow_nan=False),'utf8')
def write(p,song):
    save(p,song)
    Path(p).with_suffix('.inputs.txt').write_text('\n\n'.join('【'+k+'】\n'+v for k,v in fields(song['rows']).items()),'utf8')
