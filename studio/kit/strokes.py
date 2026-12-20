"""Original strokes. Coordinates in an em square, origin at top left."""
import re,json
from pathlib import Path
sample={'月':[[[.23,.11],[.23,.47],[.21,.7],[.17,.82],[.09,.94]],[[.23,.11],[.81,.11],[.81,.91],[.66,.87]],[[.23,.37],[.81,.37]],[[.23,.63],[.81,.63]]],
'日':[[[.2,.12],[.2,.92]],[[.2,.12],[.8,.12],[.8,.92]],[[.2,.5],[.8,.5]],[[.2,.89],[.8,.89]]],
'し':[[[.32,.09],[.31,.45],[.31,.72],[.36,.84],[.46,.88],[.59,.86],[.72,.79],[.87,.64]]],
'い':[[[.12,.2],[.13,.48],[.16,.63],[.23,.78],[.31,.82],[.42,.61]],[[.66,.2],[.78,.33],[.85,.49],[.87,.64]]],
'く':[[[.68,.09],[.27,.475],[.26,.51],[.7,.9]]]}
def draw(src,word,data=None):
    chars={**sample,**(data or {})}
    if not word or len(word)>12:raise ValueError('1〜12字')
    paths=[(j,a) for j,ch in enumerate(word) for a in chars[ch]]
    if not paths:raise ValueError('空の筆順')
    src=re.sub(r'(?ms)^      Stroke1 = PolylineMask .*?(?=^      },\n    },\n  },\n})','',src)
    code='';back='MixBase'
    for i,(j,pts) in enumerate(paths,1):
        if len(pts)<2:raise ValueError('2点以上必要です')
        points=','.join('{ Linear = true, X = %.7f, Y = %.7f }'%((x-.5)*.21,(.5-y)*.21*16/9) for x,y in pts if 0<=x<=1 and 0<=y<=1)
        if points.count('Linear')!=len(pts):raise ValueError('筆順座標が範囲外です')
        n=len(word);d=j-(n-1)/2
        p=f'local v=TKVoice.Vertical>0 local z=math.min(1,(v and .44 or .8)/(.238*{n}))*TKVoice.MainScale '
        expr=f':local f=(time-comp.RenderStart-TKVoice.Delay)*TKVoice.Tempo return math.max(0,math.min(1,f*{len(paths)}/math.max(1,comp.RenderEnd-comp.RenderStart)-{i-1}))'
        code+=f'''      Stroke{i} = PolylineMask {{
        Inputs = {{
          MaskWidth = Input {{ Value = 1920, }},
          MaskHeight = Input {{ Value = 1080, }},
          Solid = Input {{ Value = 0, }},
          Size = Input {{ Expression = ":{p}return z", }},
          BorderWidth = Input {{ Expression = "TKVoice.Brush", }},
          Center = Input {{ Expression = ":{p}return Point(.5+TKVoice.OffsetX+(v and 0 or {d}*.238*z),.5+TKVoice.OffsetY-(v and {d}*.423*z or 0))", }},
          Level = Input {{ Expression = "Stroke{i}.WriteLength>0 and 1 or 0", }},
          WriteLength = Input {{ Expression = "{expr}", }},
          Polyline = Input {{ Value = Polyline {{ Points = {{ {points} }} }}, }},
        }},
      }},
      InkStroke{i} = Background {{
        Inputs = {{
          Width = Input {{ Value = 1920, }},
          Height = Input {{ Value = 1080, }},
          UseFrameFormatSettings = Input {{ Value = 1, }},
          TopLeftRed = Input {{ Expression = "TKPen.Red1", }},
          TopLeftGreen = Input {{ Expression = "TKPen.Green1", }},
          TopLeftBlue = Input {{ Expression = "TKPen.Blue1", }},
          EffectMask = Input {{ SourceOp = "Stroke{i}", Source = "Mask", }},
        }},
      }},
      Draw{i} = Merge {{
        Inputs = {{
          Background = Input {{ SourceOp = "{back}", Source = "Output", }},
          Foreground = Input {{ SourceOp = "InkStroke{i}", Source = "Output", }},
        }},
      }},
'''
        back='Draw'+str(i)
    return re.sub('MainOutput1 = InstanceOutput { SourceOp = "[^"]+"',f'MainOutput1 = InstanceOutput {{ SourceOp = "{back}"',src).replace('      },\n    },\n  },\n}\n',code+'      },\n    },\n  },\n}\n')
