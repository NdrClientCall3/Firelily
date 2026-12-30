import bpy
bpy.ops.wm.open_mainfile(filepath='G:/Firelily_game/model3d/body2/steps/29.blend')
L=[(o.name,len(o.data.vertices),len(o.data.polygons),[m.type for m in o.modifiers],[round(x,3) for x in o.dimensions]) for o in bpy.data.objects if o.type=='MESH']
for l in L: print('O',l)
for o in list(bpy.data.objects):
    if not any(k in o.name for k in('手','脚')): bpy.data.objects.remove(o)
bpy.ops.outliner.orphans_purge(do_recursive=True)
print('KEEP',[o.name for o in bpy.data.objects]); bpy.ops.wm.save_as_mainfile(filepath='G:/Firelily_game/model3d/body3/输入/手和脚.blend')
