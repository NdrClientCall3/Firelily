import bpy,numpy as np
bpy.ops.wm.open_mainfile(filepath='G:/Firelily_game/model3d/body3/脚2/脚.blend')
for o in bpy.data.objects:
    if o.type!='MESH': print(o.name,o.type); continue
    m=o.data; v=np.array([(o.matrix_world@x.co)[:] for x in m.vertices]); print(o.name,len(v),len(m.polygons),[x.name for x in m.materials if x],[q.type for q in o.modifiers],o.hide_render,v.min(0).round(4),v.max(0).round(4))
    for z in(.099,.09,.08,.06,.045,.03,.015):
        q=v[abs(v[:,2]-z)<.006]; 
        if len(q) and len(v)>300: print('  z%.3f'%z,q.min(0).round(3),q.max(0).round(3))
