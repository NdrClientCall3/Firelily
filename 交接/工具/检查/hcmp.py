import bpy,numpy as np
def L(p,n):
    bpy.ops.wm.open_mainfile(filepath=p); o=bpy.data.objects[n]; return np.array([v.co[:] for v in o.data.vertices])
A=L('G:/Firelily_game/model3d/定稿备份/火莉莉_头_脸型定稿.blend','头')
for p,n in (('G:/Firelily_game/model3d/body3/火莉莉_身体_未绑定.blend','头身'),('G:/Firelily_game/model3d/head2/火莉莉_头.blend','头')):
    B=L(p,n); a=A[A[:,2]>1.33]; B=B[B[:,2]>1.2]; d=np.array([np.min(np.linalg.norm(B-q,axis=1)) for q in a]); print('CMP',n,len(a),'max mm %.4f'%(d.max()*1000))
a=A[(A[:,2]>1.285)&(A[:,1]<-.05)]; print('chin pts',len(a))
