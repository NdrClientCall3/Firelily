import bpy,json,numpy as np
bpy.ops.wm.open_mainfile(filepath='G:/Firelily_game/model3d/body3/火莉莉_身体_已绑定.blend')
for o in bpy.data.objects:
    if o.type=='ARMATURE': print(o.name,len(o.data.bones),[(b.name,b.parent.name if b.parent else None,[round(x,3) for x in b.head_local],[round(x,3) for x in b.tail_local]) for b in o.data.bones if not b.name[:2] in('th','ix','md','rg','lt') or b.name[:3]=='thi'])
    elif o.type=='MESH': m=o.data; print(o.name,len(m.vertices),len(m.polygons),[x.name for x in m.materials if x],[q.type for q in o.modifiers],o.hide_render,[k.name for k in m.shape_keys.key_blocks][:60] if m.shape_keys else '',len(o.vertex_groups),[a.name for a in m.attributes if not a.name.startswith('.')],o.parent.name if o.parent else None)
    else: print(o.name,o.type) if not o.name.startswith('关节') else None
