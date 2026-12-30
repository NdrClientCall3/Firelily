import bpy,sys
import os; bpy.ops.wm.open_mainfile(filepath=os.environ.get('BODY','G:/Firelily_game/model3d/body/火莉莉_素体.blend'))
for o in bpy.data.objects:
    print(o.name,o.type,o.hide_render,[m.type for m in o.modifiers],o.matrix_world.to_translation(), len(o.data.vertices) if o.type=='MESH' else '')
    if o.type=='MESH':
        print([ (a.name,a.data_type,a.domain) for a in o.data.attributes], [k.name for k in o.data.shape_keys.key_blocks] if o.data.shape_keys else None)
import numpy as np
o=bpy.data.objects[os.environ.get('BODYOBJ','素体_正式')];m=o.data
v=np.empty(len(m.vertices)*3);m.vertices.foreach_get('co',v);v=v.reshape(-1,3)
f=np.array([p.vertices[:] for p in m.polygons])
a=m.attributes['part'];p=np.array([x.value for x in a.data]) 
np.savez('G:/Firelily_game/model3d/clothes/'+__import__('os').environ.get('BD','tmp')+'/body.npz',v=v,f=f,part=p)
