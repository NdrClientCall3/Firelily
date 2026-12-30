# blender -b --python 存臂.py -- 底.blend 新.npz 出.blend   只挪点，材质、权重、骨架都原样；形变跟着一起挪
import bpy,sys,numpy as np
a=sys.argv[sys.argv.index('--')+1:]; d=np.load(a[1]); bpy.ops.wm.open_mainfile(filepath=a[0]); o=bpy.data.objects['头身']; me=o.data; n=len(me.vertices); g=lambda c:(lambda q:(c.foreach_get('co',q),q.reshape(-1,3))[1])(np.empty(n*3)); P=g(me.vertices).copy(); assert len(d['P'])==n; D=d['P']-P; D[np.abs(D).max(1)<1e-6]=0
for k in me.shape_keys.key_blocks: q=g(k.data)+D; k.data.foreach_set('co',q.ravel())
me.vertices.foreach_set('co',(P+D).ravel()); me.update()
for nm,s in(('手_细线_L',1),('手_细线_R',-1)):
    x=bpy.data.objects[nm]; m=len(x.data.vertices); w=np.array([v.co[:] for v in x.data.vertices]); M=np.array(x.matrix_world); W=w@M[:3,:3].T+M[:3,3]; T=d['细线']*[s,1,1]; print(nm,'对得上' if np.abs(W-T).max()<.01 else '次序不同',np.abs(W-T).max().round(4)); x.data.vertices.foreach_set('co',((T-M[:3,3])@np.linalg.inv(M[:3,:3]).T).ravel())
bpy.ops.wm.save_as_mainfile(filepath=a[2],compress=True); print('存',a[2],'动了',(np.abs(D).max(1)>0).sum())
