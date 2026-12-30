import bpy,sys
sc=bpy.context.scene; print('ENG',sc.render.engine,'VT',sc.view_settings.view_transform,'cam',sc.camera)
for o in bpy.data.objects:
    if o.type in('LIGHT','CAMERA','ARMATURE'): print(o.type,o.name,tuple(round(x,3) for x in o.matrix_world.translation),tuple(round(x,2) for x in o.rotation_euler),o.hide_render, o.parent and o.parent.name)
    if o.type=='MESH' and not o.name.startswith('mmd') and len(o.data.vertices)>500:
        print('MESH',o.name,len(o.data.vertices),[round(x,2) for x in o.dimensions],o.hide_render,[m.name if m else None for m in o.data.materials][:30],[a.name for a in o.data.color_attributes],[u.name for u in o.data.uv_layers])
        for m in o.modifiers: print('   MOD',m.type,m.name,m.show_render)
for i in bpy.data.images: print('IMG',i.name,tuple(i.size),i.packed_file is not None,i.filepath[-60:])
