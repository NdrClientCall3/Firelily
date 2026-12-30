# blender -b --factory-startup --python 查接口.py -- 文件.blend   接合后核对
import bpy,sys,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from collections import Counter
a_=sys.argv[sys.argv.index('--')+1:]; f=a_[0]; U=a_[1] if len(a_)>1 else 'G:/Firelily_game/model3d/body3/形体3/火莉莉_身体_未绑定.blend'      # 第二个参数：接的是哪具身体
g=lambda o:np.array([v.co[:] for v in o.data.vertices])
bpy.ops.wm.open_mainfile(filepath=U); a=bpy.data.objects['头身']; Pa=g(a); hd=sorted({v for p in a.data.polygons if a.data.materials[p.material_index].name in('face','ear','mouthin','lash') for v in p.vertices}); at0={k:np.array([a.data.attributes[k].data[i].value for i in hd]) for k in('_SB','_BL') }; K0=np.array([[k.data[i].co[:] for i in hd] for k in a.data.shape_keys.key_blocks])
bpy.ops.wm.open_mainfile(filepath=f); o=bpy.data.objects['头身']; me=o.data; P=g(o); print('头的点序、位置、形变、属性一致',np.abs(P[hd]-Pa[hd]).max()<1e-6,np.abs(np.array([[k.data[i].co[:] for i in hd] for k in me.shape_keys.key_blocks])-K0).max()<1e-6,[bool(np.allclose(np.array([me.attributes[k].data[i].value for i in hd]),at0[k])) for k in at0])
h=[v for v in me.vertices if len(v.groups)]; print('带手骨权重的点',len(h),'权重和',min(sum(x.weight for x in v.groups) for v in h),[x.name for x in o.vertex_groups]); print('_BL 手脚范围',[round(float(x),2) for x in np.percentile([me.attributes['_BL'].data[v.index].value for v in me.vertices if v.co.x>.28 or v.co.z<.09],(0,50,100))])
e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m=e.to_mesh(); T=BVHTree.FromPolygons([v.co for v in m.vertices],[tuple(p.vertices) for p in m.polygons])
def out(p): q,n,_,d=T.find_nearest(Vector(p)); return (Vector(p)-q).dot(n)*1000
for c in sorted(bpy.data.collections,key=lambda c:c.name):
    if c.name.startswith(('骨架_手','骨架_脚','骨架_小腿端')):
        z=[(max(out(o_.matrix_world@v.co) for v in list(o_.data.vertices)[::4]),o_.name) for o_ in c.objects if o_.type=='MESH']; print(c.name,len(c.objects),'父',[p.name for p in bpy.data.collections if c.name in p.children],'最靠外(负=在皮肤里) 毫米',[(round(x,1),n) for x,n in sorted(z)[-3:]])
for k in('手_细线','脚_细线'): L,R=bpy.data.objects[k+'_L'],bpy.data.objects[k+'_R']; d=[abs(out(v.co)) for v in list(L.data.vertices)[::7]]; print(k,'左右镜像',np.abs(g(L)*[-1,1,1]-g(R)).max()<1e-6,'离皮肤最多',round(max(d),2),[x.name for x in L.data.materials])
A,B=bpy.data.objects['手_骨架_L'],bpy.data.objects['手_骨架_R']; print('手骨',[b.name for b in B.data.bones][:4],'镜像差',max((np.array(b.head_local)*[-1,1,1]-np.array(B.data.bones[b.name[:-1]+'R'].head_local)).__abs__().max() for b in A.data.bones)); print('手骨起点',[round(x,3) for x in A.data.bones['handL'].head_local],'关节_腕',[round(x,3) for x in bpy.data.objects['关节_腕_L'].location])
c=Counter(k for p in me.polygons for k in p.edge_keys); print('一条边三个面以上',sum(v>2 for v in c.values()),'材质',[m.name for m in me.materials])
