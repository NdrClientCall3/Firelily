import bpy
bpy.ops.wm.open_mainfile(filepath='G:/Firelily_game/model3d/clothes/火莉莉_衣服_已绑定.blend')
for o in bpy.data.objects:
    if o.type=='MESH': print(o.name,o['wear'],len(o.data.polygons),[m.name for m in o.data.materials],[m.type for m in o.modifiers],[a.name for a in o.data.attributes if a.name[0]=='_' or a.name=='Col'],o.parent.name)
    else: print(o.name,o.type,len(o.data.bones))
