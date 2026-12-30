import bpy,numpy as np
from mathutils.bvhtree import BVHTree
B='G:/Firelily_game/model3d/body3/'
def rd(f):
    bpy.ops.wm.open_mainfile(filepath=f); D={}
    for o in bpy.data.objects:
        if o.type=='MESH': D[o.name]=(np.array([v.co[:] for v in o.data.vertices]),[tuple(p.vertices) for p in o.data.polygons],[p.material_index for p in o.data.polygons],np.array(o.matrix_world))
        else: D[o.name]=(np.array(o.matrix_world),)
    o=bpy.data.objects['头身']; me=o.data; K=np.array([[v.co[:] for v in k.data] for k in me.shape_keys.key_blocks]); W=[[(g.group,round(g.weight,6)) for g in v.groups] for v in me.vertices]; A={a.name:np.array([getattr(x,'value',0) for x in a.data]) for a in me.attributes if a.name in('_SB','_BL','blush','wb','line')}; return D,K,W,A
D0,K0,W0,A0=rd(B+'定稿备份/火莉莉_身体_定稿_改手臂前.blend'); D,K,W,A=rd(B+'火莉莉_身体_定稿.blend')
print('物体一样',set(D)==set(D0),'动过的物体',[n for n in D if not all(np.array_equal(a,b) if isinstance(a,np.ndarray) else a==b for a,b in zip(D[n],D0[n]))]); a,b=D0['头身'],D['头身']; print('点数面序材质一样',len(a[0])==len(b[0]),a[1]==b[1],a[2]==b[2],'权重一样',W==W0,'属性一样',all(np.array_equal(A[k],A0[k]) for k in A0),'形变差不变',np.abs((K-K[:1])-(K0-K0[:1])).max())
m=np.abs(b[0]-a[0]).max(1)>1e-6; print('动了',m.sum(),'点，z',b[0][m,2].min().round(3),b[0][m,2].max().round(3),'x',b[0][m,0].min().round(3),b[0][m,0].max().round(3))
o=bpy.data.objects['头身']; me=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; V=[v.co.copy() for v in me.vertices]; G=[tuple(p.vertices) for p in me.polygons]; G=[g for g in G if all(V[i].x>.14 for i in g)]; t=BVHTree.FromPolygons(V,G); print('手臂手自穿',len([1 for i,j in t.overlap(t) if i<j and not set(G[i])&set(G[j])]))
