import bpy,numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
R='G:/Firelily_game/model3d/'
def get(f,names):
    bpy.ops.wm.open_mainfile(filepath=f); o_={}
    for n in names:
        m=bpy.data.objects[n].data; o_[n]=(np.array([v.co[:] for v in m.vertices]),[tuple(p.vertices) for p in m.polygons],[m.materials[p.material_index].name for p in m.polygons])
    return o_
b=get(R+'body3/火莉莉_身体_已绑定.blend',['身体_正式'])['身体_正式']; T=BVHTree.FromPolygons(b[0].tolist(),b[1])
for f,t in((R+'clothes/tmp/上一版_已绑定.blend','旧'),(R+'clothes/火莉莉_衣服_已绑定.blend','新')):
    bpy.ops.wm.open_mainfile(filepath=f); q=[n for n in bpy.data.objects.keys() if n in('上衣','白短袖','白短裤','上衣_正式','白短袖_正式','白短裤_正式')]
    for n,(P,F,M) in get(f,q).items():
        k=np.array(sorted({i for p,m in zip(F,M) if m!='mline' for i in p})); d=[]; 
        for i in k: c,nn,_,r=T.find_nearest(Vector(P[i])); d.append(r if (Vector(P[i])-c).dot(nn)>0 else -r)
        d=np.array(d); sl=(np.abs(P[k,0])>.135)&(P[k,2]<1.12) if '裤' not in n else P[k,2]<.63; print('隙',t,n,'最近 %.1f mm'%(d.min()*1e3),'袖口/裤口 %.1f..%.1f 平均 %.1f'%tuple(x*1e3 for x in(d[sl].min(),d[sl].max(),d[sl].mean())),'每点骨数够',len(k))
