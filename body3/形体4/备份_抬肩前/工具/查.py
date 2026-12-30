import bpy,numpy as np
from collections import Counter
from mathutils.bvhtree import BVHTree
from mathutils import Vector
H='G:/Firelily_game/model3d/body3/形体4/'; s=np.load(H+'工具/起点.npz')
def rd(f):
    bpy.ops.wm.open_mainfile(filepath=H+f); o=bpy.data.objects['头身']; me=o.data; K=np.array([[v.co[:] for v in k.data] for k in me.shape_keys.key_blocks]); return o,K,np.array([v.co[:] for v in me.vertices]),[tuple(p.vertices) for p in me.polygons],[me.materials[p.material_index].name for p in me.polygons]
o,K0,P0,F0,m0=rd('起点.blend'); oth={x.name:np.array([v.co[:] for v in x.data.vertices]) for x in bpy.data.objects if x.type=='MESH' and not x.name.startswith('骨_') and x.name not in('头身','描边壳')}
o,K,P,F,m=rd('火莉莉_身体_未绑定.blend'); n=len(P0); D=np.abs(P[:n]-P0).max(1); t=s['tag']
print('点',n,'→',len(P),'面',len(F0),'→',len(F),'全四边',all(len(f)==4 for f in F),[(x.type,x.levels if x.type=='SUBSURF' else '') for x in o.modifiers])
for k,v in((5,'头'),(3,'手和腕口'),(4,'脚和踝口')): print(v,'动了毫米',(D[t==k].max()*1000).round(4))
import sys; sys.path.insert(0,H); from 脖子位移 import _新; h=t==5; print('头那截和 _新 之差',np.abs(P[:n][h]-P0[h]-_新(P0[h])).max(),'动了',(D[h]>2e-5).sum(),'点，最高 z',P0[h][D[h]>2e-5][:,2].max().round(3),'最前 y',P0[h][D[h]>2e-5][:,1].min().round(3)); sys.path.insert(0,'G:/Firelily_game/model3d/body3/形体3/工具'); import 找口; C0,_=找口.chains([list(f) for f in F0],P0); C1,_=找口.chains([list(f) for f in F],P); [print(k,[(len(c),len(c[0]),P_[c[-1]].mean(0).round(4).tolist()) for c in C[:2]]) for k,C,P_ in(('环串 起点',C0,P0),('环串 现在',C1,P))]
print('其余物体没动',all(np.allclose(np.array([v.co[:] for v in bpy.data.objects[k].data.vertices]),q) for k,q in oth.items()),'形变差不变',max(np.abs((K[i]-K[0])[:n]-(K0[i]-K0[0])).max() for i in range(len(K))),'新点形变',np.abs(K[1:,n:]-K[0,n:]).max(),'基础=网格',np.abs(K[0]-P).max())
print('中线',np.abs(P[np.abs(P[:,0])<1e-7,0]).max(),'最小x',P[:,0].min(),'手臂(肘以下)动了',(D[(t==2)&(P0[:,2]<1.0)].max()*1000).round(4),'小腿',(D[(t==1)&(P0[:,2]<.46)].max()*1000).round(4))
c=Counter(tuple(sorted((a,b))) for f in F for a,b in zip(f,f[1:]+f[:1])); print('非流形边',sum(v>2 for v in c.values()),Counter(m))
me=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; V=[v.co.copy() for v in me.vertices]; ms=[x.name for x in me.materials]; G=[tuple(p.vertices) for p in me.polygons if ms[p.material_index] in('form','skin')]; G=[g for g in G if all(V[i].z>.10 and abs(V[i].x)<.285 for i in g)]; bt=BVHTree.FromPolygons(V,G); bad=[(a,b) for a,b in bt.overlap(bt) if a<b and not set(G[a])&set(G[b])]; print('自穿',len(bad),[tuple(round(c,3) for c in V[G[a][0]]) for a,b in bad[:5]])
q=[]
for g in G:
    a=[V[i] for i in g]; e=[(a[(i+1)%4]-a[i]).normalized() for i in range(4)]; q.append((min(e[i].cross(e[(i+1)%4]).length for i in range(4)),a[0][:]))
q.sort(key=lambda x:x[0]); print('最扁角 sin',round(q[0][0],3),[round(c,3) for c in q[0][1]]); W=np.array([v[:] for v in V]); print('高低',W[:,2].min().round(4),W[:,2].max().round(4),[(c.name,len(c.objects)) for c in bpy.data.collections])
# 骨头有没有露出皮肤
al=BVHTree.FromPolygons(V,[tuple(p.vertices) for p in me.polygons]); out=Counter()
for b in bpy.data.objects:
    if b.type=='MESH' and b.name.startswith('骨_'):
        for v in b.data.vertices:
            p=b.matrix_world@v.co; c_,nn,_,ds=al.find_nearest(p)
            if (p-c_).dot(nn)>.0005: out[b.name]=max(out[b.name],round(ds*1000,1))
print('露出的骨 毫米',dict(out))
