import sys; sys.path.insert(0,'G:/Firelily_game/model3d/body3/手2'); sys.path.insert(0,'G:/Firelily_game/model3d/body3/tools')
from 看手 import *
import json
j=np.load('tmp/bones.npz',allow_pickle=True); sc=scene((.10,.10,.11)); bm=mat('b',(.93,.88,.76)); O={}
for key in ('平','静'):
    O[key]=[mesh(sc,key+str(i),P,F,bm) for i,(P,F) in enumerate(j[key])]
d=np.load(sys.argv[-2]); sk=mesh(sc,'皮',d['P'],d['F'],mat('s',(.95,.72,.62)))
def show(k,skin): 
    for q,l in O.items(): [setattr(o,'hide_render',q!=k) for o in l]
    sk.hide_render=not skin
I=[]
show('平',False); I+=shoot(sc,['背','掌'],(66,-14,0),160,560,760,'tmp/g',save=False)
show('静',False); I+=shoot(sc,['拇侧'],(66,-14,-12),160,560,760,'tmp/g',save=False)
show('静',True)
def over(v,c):
    sc.display.shading.show_xray=False; sk.hide_render=True; a=shoot(sc,[v],c,160,560,760,'tmp/g',save=False)[0]; sk.hide_render=False; [setattr(o,'hide_render',True) for o in O['静']]; b=shoot(sc,[v],c,160,560,760,'tmp/g',save=False)[0]; [setattr(o,'hide_render',False) for o in O['静']]
    m=(np.abs(a-a[0,0]).sum(2,keepdims=True)>.06); return np.where(m,a*.72+b*.28,b*.55+a*.45)
for v,c in (('背',(66,-14,0)),('掌',(66,-14,0)),('拇侧',(66,-14,-12)),('尖',(66,-12,-14))): I.append(over(v,c))
for n,a in zip(('平背','平掌','静侧','叠背','叠掌','叠侧','叠尖'),I): img.save(f'tmp/骨_{n}.png',a)
