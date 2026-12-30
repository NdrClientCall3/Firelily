# 把 36F 的坐标写进成品（点序、面不变），作为后面膝肘脖根那步的底子
import sys; sys.path.insert(0,'G:/Firelily_game/model3d/body2/steps'); from body import *; import os,shutil
b=Whole('36F'); P=np.array([v.co[:] for v in b.bm.verts],np.float32); os.makedirs(TMP+'v1',exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=TMP+'v0/火莉莉_身体_未绑定.blend'); m=bpy.data.objects['身体'].data; F=[tuple(p.vertices) for p in m.polygons]; Q=np.array([v.co[:] for v in m.vertices]); O=np.load(TMP+'36.npz')['P']; assert len(P)==len(Q) and np.abs(O-Q).max()<1e-6; m.vertices.foreach_set('co',P.ravel()); m.update(); assert F==[tuple(p.vertices) for p in m.polygons]
bpy.ops.wm.save_as_mainfile(filepath=TMP+'v1/火莉莉_身体_未绑定.blend',compress=True); shutil.copy(TMP+'v0/火莉莉_头_收脖.blend',TMP+'v1/'); d=np.linalg.norm(P-Q,axis=1); print('INFO 动了',int((d>1e-6).sum()),'点 最大 %.1f mm'%(d.max()*1e3),'点数面数',len(P),len(F))
