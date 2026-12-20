"""Export only the files needed to rebuild and check a public release."""
from pathlib import Path
import argparse
import hashlib
import io
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parents[1]
# Keep the inventory explicit. New files require a deliberate addition here.
PUBLIC = tuple(sorted(""".gitattributes
.gitignore
LICENSE
README.md
demo/Pulse.wav
demo/lyrics.srt
demo/song.json
requirements-test.txt
studio/audit.py
studio/base/一字ずつ.setting
studio/base/一斉フェード.setting
studio/base/交互に合流.setting
studio/base/基本・歌詞と読み.setting
studio/base/奥から手前へ.setting
studio/base/扇開き.setting
studio/base/波打ち.setting
studio/base/追い色.setting
studio/build.py
studio/cards.py
studio/effects.py
studio/extend.py
studio/frames.py
studio/graph.py
studio/guide.md
studio/kit/audio.py
studio/kit/batch.lua
studio/kit/fairlight.lua
studio/kit/markers.lua
studio/kit/moon.py
studio/kit/notes.py
studio/kit/place.lua
studio/kit/score.py
studio/kit/strokes.py
studio/kit/timeline.py
studio/lyrics.py
studio/motions.py
studio/native.py
studio/polish.py
studio/privacy.py
studio/repository.py
studio/screens.py
studio/test_titles.py
studio/test_tools.py
studio/typography.py
studio/verify.py""".splitlines()))
WAVE = 'demo/Pulse.wav'
PULSE_HASH = '21a6d0a8824bb2c95d26ac8b31d1b96b40e4c1c220b76e0d22b17db5e1efa140'


def ignore_list():
    rules = ['# Public source files only. Regenerate with studio/repository.py --write-ignore.',
             '*', '!/demo/', '!/studio/', '!/studio/base/', '!/studio/kit/']
    return '\n'.join(rules + ['!/' + key for key in PUBLIC]) + '\n'


def check_public_text(key, text, label):
    from privacy import check_text
    # The README links only to the project release page and the two downloads.
    if key == 'README.md':
        page = 'https:' + '//github.com/GenesisOmniarch/Tsukikage-DaVinci-Resolve/releases'
        for suffix in ('', '/latest/download/ASSETS.md', '/latest/download/TSUKIKAGE.drfx'):
            text = text.replace('](' + page + suffix + ')', '](release)')
    check_text(text, label)


def source_files(folder=ROOT):
    from privacy import check_text
    if len(PUBLIC) != len(set(PUBLIC)):
        raise ValueError('Duplicate source entry')
    files = {}
    for number, key in enumerate(PUBLIC, 1):
        label = f'source item {number}'
        file = folder / key
        check_text(key, label)
        if not file.is_file() or file.resolve() != file.absolute():
            raise ValueError(f'{label}: missing file or unexpected link')
        data = file.read_bytes()
        if key == WAVE:
            if hashlib.sha256(data).hexdigest() != PULSE_HASH:
                raise ValueError('Unexpected demo audio')
        else:
            data = data.replace(b'\r\n', b'\n')
            check_public_text(key, data.decode('utf-8-sig'), label)
        files[key] = data
    if files['.gitignore'] != ignore_list().encode():
        raise ValueError('Refresh .gitignore using --write-ignore')
    return files


def check_index(folder, files):
    # Read the index itself, including what was staged before a subsequent edit.
    def git(*args):
        return subprocess.run(['git', *args], cwd=folder, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, check=True).stdout
    if git('rev-parse', '--show-prefix').strip():
        raise ValueError('Run from the repository root')
    entries = git('ls-files', '--stage', '-z').split(b'\0')
    pending = set(files)
    for entry in filter(None, entries):
        head, path = entry.split(b'\t', 1)
        mode, blob, stage = head.split()
        key = path.decode('utf8')
        if key not in pending or stage != b'0' or mode not in (b'100644', b'100755'):
            raise ValueError('Unexpected staged file or mode')
        if git('cat-file', 'blob', blob.decode('ascii')) != files[key]:
            raise ValueError('Staged data differs from the checked source')
        pending.remove(key)
    if pending:
        raise ValueError('The Git index is incomplete')
    print('Git index matches public source')


def export(folder, files):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w') as z:
        for name, data in files.items():
            item = zipfile.ZipInfo(name)
            item.create_system = 0
            z.writestr(item, data, zipfile.ZIP_DEFLATED, 6)
    with zipfile.ZipFile(buf) as z:
        if z.testzip() or tuple(z.namelist()) != PUBLIC or z.comment:
            raise ValueError('Unexpected source ZIP')
        for item in z.infolist():
            if item.extra or item.comment or z.read(item) != files[item.filename]:
                raise ValueError('Source ZIP differs from the checked source')
    folder.mkdir(exist_ok=True, parents=True)
    target = folder / 'TSUKIKAGE-source.zip'
    target.write_bytes(buf.getvalue())
    print('Source ZIP SHA-256', hashlib.sha256(buf.getvalue()).hexdigest())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--index', action='store_true', help='Check the staged Git files as well')
    parser.add_argument('--write-ignore', action='store_true', help='Update .gitignore from the public list')
    parser.add_argument('--export', type=Path, help='Output directory for a clean source ZIP')
    args = parser.parse_args()
    if args.write_ignore:
        (ROOT / '.gitignore').write_text(ignore_list(), encoding='utf8', newline='\n')
    checked = source_files()
    print('Public source checked', len(checked))
    if args.index:
        check_index(ROOT, checked)
    if args.export:
        export(args.export, checked)
