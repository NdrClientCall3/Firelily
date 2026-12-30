import bpy,numpy as np
bpy.ops.wm.open_mainfile(filepath='G:/Firelily_game/model3d/head/火莉莉_头.blend'); dg=bpy.context.evaluated_depsgraph_get(); m=bpy.data.objects['头'].evaluated_get(dg).to_mesh()
F=np.full((len(m.polygons),4),-1)
for i,p in enumerate(m.polygons): F[i,:len(p.vertices)]=list(p.vertices)[:4]
np.savez('G:/Firelily_game/model3d/body/tmp/head.npz',P=np.array([v.co[:] for v in m.vertices]),F=F)
