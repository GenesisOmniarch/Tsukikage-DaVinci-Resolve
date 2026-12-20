"""Reject unintended local data in the release. Never include matched text in diagnostics."""
import html, os, re, struct, unicodedata, urllib.parse
from pathlib import Path, PurePosixPath

def clean(value):
    s=unicodedata.normalize('NFKC',value)
    for _ in range(2):
        s=html.unescape(urllib.parse.unquote(s))
    s=re.sub(r'\\u([0-9a-fA-F]{4})',lambda m:chr(int(m[1],16)),s)
    return unicodedata.normalize('NFKC',s).replace('\\','/').casefold()

def identifiers():
    names=[Path.home().name,*(os.getenv(key,'') for key in ('USERNAME','COMPUTERNAME','USERDOMAIN'))]
    return {clean(n) for n in names if len(n)>=4 and n.casefold() not in
            {'administrator','system','workgroup','user','users','default','guest','desktop','windows','sandbox'}}

RULES={
 'path':r'(?<!\w)[a-z]:/+|(?:^|/)(?:users|home|profiles|documents and settings|ユーザー|private/var|volumes)/+|file[:]/+|(?:onedrive|dropbox|icloud)(?:/| - )|(?:appdata|documents|desktop|downloads)/|//[^/\s]+/(?:share|users|home)/',
 'contact':r'@(?:[\w-]+\.)+[a-z]{2,}|mailto[:]|(?:https?|ftp|ssh)://|(?:tel|sms):\+?\d|〒\s*\d|(?:[都道府県][一-龥]{1,6}[市区郡])|[0-9]+丁目',
 'number':r'(?<![\w.])(?:\+81[ -]?|0)[1-9]\d{0,3}[- ]\d{1,4}[- ]\d{4}(?!\d)|(?<![\w.])0[789]0\d{8}(?!\w)',
 'host':r'(?:desktop|laptop)-[a-z0-9]{5,}|\bs-1-5-\d+-\d+|\b[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}\b|(?:[0-9a-f]{2}:){5}[0-9a-f]{2}',
 'secret':r'password\s*[:=]|api[_-]?key\s*[:=]|private\skey-{5}|bearer\s+[a-z0-9]|access_token\s*[:=]|client_secret\s*[:=]',
}
patterns={k:re.compile(v,re.MULTILINE) for k,v in RULES.items()}

def check_text(text,where):
    if '\0' in text: raise ValueError(f'{where}: unexpected binary content')
    s=clean(text)
    if any(name in s for name in identifiers()):raise ValueError(f'{where}: machine identifier')
    for key,pattern in patterns.items():
        if pattern.search(s):raise ValueError(f'{where}: {key}')

def check_container(z):
    if z.comment:raise ValueError('Archive comment')
    for pos,item in enumerate(z.infolist(),1):
        label=f'item {pos}'
        path=PurePosixPath(item.filename)
        check_text(item.filename,label)
        if item.extra or item.comment or item.flag_bits & 1 or item.date_time!=(1980,1,1,0,0,0):
            raise ValueError(f'{label}: unexpected ZIP metadata')
        if path.is_absolute() or '..' in path.parts or '\\' in item.filename or ':' in item.filename:
            raise ValueError(f'{label}: invalid entry')
        data=z.read(item)
        if item.filename=='Support/TSUKIKAGE/Demo/Pulse.wav':
            from repository import PULSE_HASH
            import hashlib
            if hashlib.sha256(data).hexdigest()!=PULSE_HASH:
                raise ValueError('Unexpected audio')
            if not (data[:4]==b'RIFF' and data[8:16]==b'WAVEfmt ' and data[36:40]==b'data'
                    and struct.unpack_from('<I',data,16)[0]==16 and struct.unpack_from('<I',data,40)[0]+44==len(data)):
                raise ValueError('Unexpected audio metadata')
        else:check_text(data.decode('utf-8-sig'),label)
    print('Privacy checks passed',len(z.infolist()))

def check_source(folder):
    from repository import source_files
    files=source_files(folder)
    print('Public source checked',len(files))
    return files


def check_docs(folder):
    entries=list(folder.iterdir())
    if {p.name for p in entries}!={'ASSETS.md','AGENTS.md','TSUKIKAGE.drfx'}:
        raise ValueError('The release folder must contain only the three public files')
    for item in entries:
        if not item.is_file() or item.is_symlink() or item.resolve()!=folder.resolve()/item.name:
            raise ValueError('Unexpected release link')
    for n in ('ASSETS.md','AGENTS.md'):
        check_text((folder/n).read_text('utf-8-sig'),n)
