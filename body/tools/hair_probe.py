import bpy,numpy as np
bpy.ops.wm.open_mainfile(filepath='G:/Firelily_game/model3d/hair/火莉莉_头发.blend')
dg=bpy.context.evaluated_depsgraph_get()
for o in bpy.data.objects:
    if o.type in('MESH','CURVE','ARMATURE'):
        if o.type=='ARMATURE': print(o.name,o.type,len(o.data.bones)); continue
        e=o.evaluated_get(dg).to_mesh(); n=np.array([o.matrix_world@v.co for v in e.vertices]) if len(e.vertices) else np.zeros((1,3))
        print(o.name,o.type,len(e.vertices),[m.type for m in o.modifiers],[m.name for m in o.data.materials if m],n.min(0).round(3),n.max(0).round(3),'H' if o.hide_render else '')
