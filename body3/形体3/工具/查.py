import sys; sys.path[:0]=['G:/Firelily_game/model3d/body3/形体3/工具','G:/Firelily_game/model3d/body3/形体3']
import bpy,numpy as np
from collections import Counter
from mathutils.bvhtree import BVHTree
from 脖子位移 import 位移
def rd(f):
    bpy.ops.wm.open_mainfile(filepath='G:/Firelily_game/model3d/body3/形体3/'+f); o=bpy.data.objects['头身']; me=o.data; K=np.array([[v.co[:] for v in k.data] for k in me.shape_keys.key_blocks]); return o,K,[tuple(p.vertices) for p in me.polygons],[me.materials[p.material_index].name for p in me.polygons]
o,K0,F0,m0=rd('起点.blend'); o,K,F,m=rd('火莉莉_身体_未绑定.blend'); P0,P=K0[0],K[0]
print('点数面数一致',len(P0)==len(P),F0==F,'全四边',all(len(f)==4 for f in F),[ (x.type,x.levels if x.type=='SUBSURF' else '') for x in o.modifiers])
hv=sorted({v for f,n in zip(F,m0) if n in('face','ear','mouthin','lash') for v in f}); d=np.abs(P-P0)[hv].max(1); mv=np.array(hv)[d>1e-6]; print('头材质的点里动了',len(mv),'z',P0[mv,2].min().round(4),P0[mv,2].max().round(4),'最大毫米',(d.max()*1000).round(2),'和位移函数之差',np.abs(P[hv]-P0[hv]-位移(P0[hv])).max())
print('下巴 前部最低',P[hv][P[hv][:,1]<-.10][:,2].min().round(4),'脸前 y<-.07 且动了的',[(P0[i].round(3).tolist()) for i in mv if P0[i,1]<-.07]); print('形变和基础一起动',max(np.abs((K[i]-K[0])-(K0[i]-K0[0])).max() for i in range(len(K))))
print('材质',Counter(m)); print('中线',np.abs(P[np.abs(P0[:,0])<1e-6,0]).max(),'最小x',P[:,0].min())
me=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; V=[v.co.copy() for v in me.vertices]; G=[tuple(p.vertices) for p in me.polygons if me.materials[p.material_index].name in('form','skin') ]; G=[g for g in G if all(V[i].z>.10 and not(abs(V[i].x)>.285) for i in g)]; t=BVHTree.FromPolygons(V,G); bad=[(a,b) for a,b in t.overlap(t) if a<b and not set(G[a])&set(G[b])]; print('躯干四肢自穿',len(bad),[tuple(round(c,3) for c in V[G[a][0]]) for a,b in bad[:6]])
q=[]; 
for g in G:
    a=[V[i] for i in g]; e=[(a[(i+1)%4]-a[i]).normalized() for i in range(4)]; q.append(min(e[i].cross(e[(i+1)%4]).length for i in range(4)))
print('最扁角 sin',min(q)); print('集合',[ (c.name,len(c.objects)) for c in bpy.data.collections])
W=np.array([v[:] for v in V]); print('全身高低',W[:,2].min().round(4),W[:,2].max().round(4))
def girth(z,x0,x1):
    s=W[(np.abs(W[:,2]-z)<.014)&(W[:,0]>x0)&(W[:,0]<x1)]; return (np.ptp(s[:,0])*1000).round(),(np.ptp(s[:,1])*1000).round()
for n,z,a,b in(('腰',.96,-.12,.12),('胸',1.06,-.108,.108),('胯',.80,-.2,.2),('大腿',.66,0,.15),('膝',.45,0,.15),('小腿',.34,0,.15),('踝上',.13,0,.15),('脖',1.262,-.1,.1)): print(n,girth(z,a,b))
print('肩最宽',(np.max(W[(W[:,2]>1.12)&(W[:,2]<1.2),0])*2000).round())
