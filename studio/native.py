"""Native Edit templates and added modes. Resolve supplies all render nodes."""
from effects import *

def tint(g,op,values):
    for k,d in zip(('Red','Green','Blue'),values):
        g.default(k+'1' if op in ('TKPen','TKVoice') else 'TopLeft'+k,d,op)
def layer(g,key,forms,args=(),inter=(),second=None):
    assert len(args)<=8 and len(inter)<=4
    g.pixel(key,forms,args,second)
    g.set(key,**{'Intermediate'+str(i+1):'='+s for i,s in enumerate(inter)})
    return key
def simple():
    g=Graph(light=True)
    g.hide('Original','Vertical','MainScale','OffsetX','OffsetY','Font','Style')
    g.default('Transparent',0,'TKVoice')
    return g
def decor(g,tag,x,y,w,h,col,a=1,**kw):
    g.rect(tag,.5,.5,w,h,col,a,**kw)
    g.set(tag+'Mask',Center=pt(x,y))
def dot(g,tag,x,y,d,col,a=1,**kw):
    decor(g,tag,x,y,d,d,col,a,kind='EllipseMask',**kw)
