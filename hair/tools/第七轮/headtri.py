# 头和耳朵的三角面导出，给 gen.py 做贴合用：blender -b 头.blend --python headtri.py
import bpy,numpy as np
dg=bpy.context.evaluated_depsgraph_get(); o=bpy.data.objects['头'].evaluated_get(dg); m=o.to_mesh(); m.calc_loop_triangles()
V=np.array([o.matrix_world@v.co for v in m.vertices]); np.savez('tools/headtri.npz',T=V[np.array([t.vertices[:] for t in m.loop_triangles])])
