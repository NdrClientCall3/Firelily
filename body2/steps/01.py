# 第 1 步（62–144 秒）：从头的脖子断口取一圈，减到 8 面，整圆；往下留一小段环带
import sys; sys.path.insert(0,'G:/Firelily_game/model3d/body2/steps'); from lib import *
from collections import Counter
with bpy.data.libraries.load(MD+'head/火莉莉_头.blend') as (a,t): t.objects=['头']
o=t.objects[0]; me=o.data; E=Counter(e for p in me.polygons for e in p.edge_keys); bd={v for e,c in E.items() if c==1 for v in e}
R=[np.array(me.vertices[v].co) for v in bd if me.vertices[v].co.z<1.267]; R.sort(key=lambda p:np.arctan2(p[0],-(p[1]+.011))); print('INFO 断口半圈点数',len(R),'整圈面数',2*(len(R)-1))
Q=[R[i*(len(R)-1)//4] for i in range(5)]                                         # 减到 8 面：每隔几点留一点
b=Body(); ns='R0 R1 R2 R3 R4'.split()
for q,n in zip(Q,ns): b.add([0 if n in('R0','R4') else q[0],q[1],q[2]],n)
yf,yb=Q[0][1],Q[-1][1]; w=max(p[0] for p in R); print('INFO 断口 宽 %.1f 厚 %.1f'%(w*2e3,(yb-yf)*1e3))
for i,n in enumerate(ns): a=math.radians(45*i); v=b.v(n); v.co=(w*math.sin(a) if 0<i<4 else 0,(yf+yb)/2-(yb-yf)/2*math.cos(a),1.266)      # 整圆
for x,y in zip(ns,ns[1:]): b.bm.edges.new((b.v(x),b.v(y)))
b.extrude_ring(' '.join(ns),'N0 N1 N2 N3 N4'); b.flat('N0 N1 N2 N3 N4',2,1.253); b.scale('N0 N1 N2 N3 N4',(0,-.0105,1.253),(1.08,1.04,1))
b.save('01'); shots(b,'01',{'底':(0,-90,(0,-.011,1.26),.26,.156,2200),'正':(0,0,(0,0,1.26),.26,.156,2200)},head=False); shots(b,'01',{'正大':(0,0,(0,0,1.27),.5,.45,1500),'侧大':(90,0,(0,0,1.27),.5,.45,1500)})
