import bpy,sys,numpy as np
for f in('火莉莉_身体_未绑定','火莉莉_头_收脖'):
    bpy.ops.wm.open_mainfile(filepath='G:/Firelily_game/model3d/body2/'+f+'.blend'); print('==',f)
    for o in bpy.data.objects:
        if o.type!='MESH': print(o.name,o.type); continue
        m=o.data; v=np.array([x.co[:] for x in m.vertices]); print(o.name,len(m.vertices),len(m.polygons),[x.name for x in m.materials],[q.type for q in o.modifiers],o.hide_render,o.matrix_world.translation[:],v.min(0).round(3),v.max(0).round(3),[a.name for a in m.attributes if not a.name.startswith('.')])
        if len(m.vertices)>3000 and f.startswith('火莉莉_身'):
            mi=np.array([p.material_index for p in m.polygons]); c=np.array([p.center[:] for p in m.polygons])
            for k in np.unique(mi): q=c[mi==k]; print('  材质',m.materials[k].name if m.materials else k,len(q),q.min(0).round(3),q.max(0).round(3))
