# 把头、头发（只读）烘成 npz，出图时垫在旁边看整体
import bpy,numpy as np
O='G:/Firelily_game/model3d/clothes/tmp/'
def dump(blend,key,skip=(),only=None):
    bpy.ops.wm.open_mainfile(filepath=blend); dg=bpy.context.evaluated_depsgraph_get(); P=[];F=[];b=0
    for o in bpy.data.objects:
        if (only and not only(o.name)) or o.type!='MESH' or o.hide_render or any(s in o.name for s in skip): continue
        m=o.evaluated_get(dg).to_mesh(); mw=o.matrix_world
        P+=[(mw@v.co)[:] for v in m.vertices]; F+=[[b+i for i in p.vertices] for p in m.polygons]; b=len(P); print(key,o.name,len(m.polygons))
    F=[f for f in F if len(f)<=4]; np.savez(O+key+'.npz',P=np.array(P),F=np.array([f+[-1]*(4-len(f)) for f in F]))
hb='G:/Firelily_game/model3d/hair/火莉莉_头发.blend'; FACE=('头','耳影','眼白','双眼皮','鼻','嘴','眉','睫','虹膜','高光'); face=lambda n:any(n.startswith(f) for f in FACE) and not n.startswith(('头带','头顶'))
dump(hb,'ctx_h1',('壳','低面'),lambda n:not face(n) and not n.startswith('头带')); import os; dump(os.environ.get('HEAD',hb),'ctx_h2',('壳','低面'),lambda n:n=='头'); dump(hb,'ctx_h3',('壳','低面'),lambda n:n.startswith('头带'))

q=[dict(np.load(O+k+'.npz')) for k in('ctx_h1','ctx_h2','ctx_h3')]; n=0; F=[]
for d in q: f=d['F'].copy(); f[f>=0]+=n; F.append(f); n+=len(d['P'])
np.savez(O+'ctx_hair.npz',P=np.concatenate([d['P'] for d in q]),F=np.concatenate(F))
