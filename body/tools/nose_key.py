# 只更新定稿 blend 里的鼻影：重算两套位置，写成形变 n_side。blender -b 火莉莉_头.blend --python tools/nose_key.py -- tmp/nose.npz
import bpy,sys,numpy as np
d=np.load(sys.argv[sys.argv.index('--')+1])
for t in 'RL':
    o=bpy.data.objects['鼻影_'+t]; me=o.data; n=len(me.vertices); c=np.zeros(n*3); me.vertices.foreach_get('co',c); c=c.reshape(-1,3); A=d['a'+t]; assert len(A)==n
    X=np.c_[A,np.ones(n)]; M,*_=np.linalg.lstsq(X,c,rcond=None); print(t,'映射误差',np.abs(X@M-c).max(),np.round(M,6).tolist())
    B=np.c_[d['b'+t],np.ones(n)]@M
    if not me.shape_keys: o.shape_key_add(name='Basis')
    k=me.shape_keys.key_blocks.get('n_side') or o.shape_key_add(name='n_side'); k.data.foreach_set('co',B.astype(np.float32).ravel()); k.value=0
bpy.ops.wm.save_mainfile()
