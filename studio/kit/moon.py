"""TSUKIKAGE local production tools. Run python moon.py -h."""
import argparse,json,re,sys
from pathlib import Path
from score import ingest,fit,save,read,write
from timeline import prepare,apply,template
from audio import extract_audio,align
from strokes import draw
def palette(image):
    from PIL import Image
    pic=Image.open(image).convert('RGB');pic.thumbnail((192,192))
    colors=sorted((c for _,c in sorted((n,pic.quantize(6).getpalette()[i*3:i*3+3]) for n,i in pic.quantize(6).getcolors())[-6:]),key=lambda c:sum(k*v for k,v in zip(c,[.2126,.7152,.0722])))
    result={}
    for k,col in zip(['TKPen','InkBase','InkRead','InkEcho'],[colors[-1],colors[0],colors[-2] if len(colors)>2 else colors[-1],colors[len(colors)//2]]):
        for c,v in zip(['Red','Green','Blue'],col):result[k+'.'+(c+'1' if k=='TKPen' else 'TopLeft'+c)]=round(v/255,5)
    return result
def preset(src):
    result={}
    for n,block in re.findall(r'^      (\w+) = \w+ \{\n(.*?)^      },',src,re.S|re.M):
        if n not in ('TKPen','TKVoice') and not n.startswith('Ink'):continue
        for k,v in re.findall(r'^          (Font|Style|(?:TopLeft)?(?:Red|Green|Blue)1?|MainScale|TrackingScale|KanaScale|RubyScale|SpaceRatio) = Input { Value = ("[^"]*"|[-.\d]+), },',block,re.M):result[n+'.'+k]=json.loads(v)
    return result
def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('command',choices='import retime timeline audio align chapters font palette save-look look strokes'.split())
    a.add_argument('input');a.add_argument('output',type=Path)
    for k in ['lyrics','font','image','preset','wav','model','data']:a.add_argument('--'+k)
    a.add_argument('--title',default='基本・歌詞と読み');a.add_argument('--fps',type=float,default=30);a.add_argument('--tail',type=float,default=3);a.add_argument('--bpm',type=float,default=0)
    a.add_argument('--separate',action='store_true')
    a.add_argument('--song-title',default='月影',help='読み込み時に使う曲名')
    args=a.parse_args();cmd=args.command;p=args.input;out=args.output
    if args.fps<=0 or args.tail<=0 or args.bpm<0:raise ValueError('fps / tail / bpm')
    if cmd=='import':
        song=ingest(p,args.fps,args.tail,args.bpm,args.lyrics)
        song['title']=args.song_title
        return write(out,song)
    if cmd=='audio':return extract_audio(p,out,args.fps,template,apply)
    if cmd=='palette':return save(out,palette(p))
    if cmd=='save-look':return save(out,preset(read(p)))
    if cmd=='look':return out.write_text(apply(template(args.title),json.loads(read(p))),'utf8')
    if cmd=='strokes':return out.write_text(draw(template('筆順で描く'),p,json.loads(read(args.data)) if args.data else None),'utf8')
    song=json.loads(read(p));rows=song['rows'];fps=song['fps']
    if cmd=='timeline':return prepare(song,out,args.title,json.loads(read(args.preset)) if args.preset else None)
    if cmd=='align':return write(out,align(args.wav,song,args.model,args.separate))
    if cmd=='retime':
        for r in rows:
            if not r.get('parents') or len(r['parents'])!=len(__import__('score').units(r.get('reading') or r['original'])):r.pop('parents',None)
            fit(r,song.get('beats',[]),True)
        return write(out,song)
    if cmd=='font':
        from fontTools.ttLib import TTFont
        font=TTFont(args.font,fontNumber=0)
        chars=set('っょきょ︑︒' + ''.join(r['original']+r.get('reading','')+r.get('ruby','') for r in rows))
        missing=sorted(c for c in chars if not c.isspace() and ord(c) not in font.getBestCmap())
        return save(out,dict(font=font['name'].getDebugName(1) or '',missing=missing))
    if cmd=='chapters':
        lines=[song['title'],''];last=-1;prev=None
        for r in rows:
            s=int(r['start']/fps);name=r.get('section') or r['original']
            if name==prev or last>=0 and s-last<10:continue
            if last==-1:s=0
            lines.append(f'{s//60:02}:{s%60:02} {name}');last=s;prev=name
        out.write_text('\n'.join(lines+['','歌詞']+[r['original'] for r in rows]),'utf8')
if __name__=='__main__':
    try:
        main()
    except (FileNotFoundError,PermissionError,IsADirectoryError):
        sys.exit('ファイルの場所と読み書きの権限を確認してください。')
    except ImportError:
        sys.exit('該当する補助機能のライブラリを確認してください。詳細は README.txt にあります。')
    except json.JSONDecodeError as err:
        sys.exit(f'JSON の書式を確認してください（{err.lineno}行目）。')
    except (UnicodeError,KeyError,IndexError,TypeError):
        sys.exit('入力データの文字コードと項目を確認してください。')
    except ValueError as err:
        message=str(err)
        if not re.match(r'^[ぁ-龠ァ-ヶ]',message) or len(message)>120:
            message='入力データの形式、時間、設定値を確認してください。'
        sys.exit(message)

