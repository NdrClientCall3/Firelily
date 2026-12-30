import bpy
for o in bpy.data.objects: print('OBJ',o.name,o.type,o.hide_render,o.hide_get(),len(o.data.vertices) if o.type=='MESH' else '',[m.type for m in o.modifiers],[c.name for c in o.users_collection])
