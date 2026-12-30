import bpy,numpy as np
bpy.ops.wm.open_mainfile(filepath='G:/Firelily_game/model3d/body2/火莉莉_头_收脖.blend'); D={}
for o in bpy.data.objects:
    if o.type!='MESH': continue
    a=np.zeros(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get('co',a); D[o.name+'|']=a.reshape(-1,3)
    if o.data.shape_keys:
        for k in o.data.shape_keys.key_blocks: b=np.zeros_like(a); k.data.foreach_get('co',b); D[o.name+'|'+k.name]=b.reshape(-1,3)
np.savez('G:/Firelily_game/model3d/head2/tmp/src.npz',**D)
