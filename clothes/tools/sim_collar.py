# step08-09 胸挡、水手领：-- 输出名 上衣模拟名 [键=值]
import sys,time; sys.path.insert(0,'G:/Firelily_game/model3d/clothes/tools'); from lib import *; import pattern as pt, collar as co
a=args(); name,sh=a[:2]; K=dict(mass=.2,ten=60,com=60,she=30,ben=30,t1=70,q=8,air=2)
for s in a[2:]: k,v=s.split('='); K[k]=float(v)
clear(); d=np.load(R+f'tmp/{sh}.npz'); p=d['P']; F,B=p[d['id_F']],p[d['id_B']]; nn=pt.STY['NN']; m=F.shape[1]//2
nF=F[-1,m:m+nn+1]; nB=B[-1,m:m+nn+1][::-1]; M=np.load(R+f'tmp/{sh}_m.npz'); so=mesh('上衣',M['P'],M['F']); T=tree(so)
cd=np.load(BD+'col_top.npz'); bo=mesh('碰撞体',cd['P'],cd['F']); Tb=tree(bo)
def hit(p,v): h=T.ray_cast(Vector(p),Vector(v)); return np.array(h[0]) if h[0] else None
G=co.build(nF,nB,hit); V,Fc,I=co.full(G)
# 起始位置推到衣身外 4 毫米（用衣身外法线）
fix=I[:,:3].ravel()
if sum(p_.normal.dot(p_.center-Vector((0,-.03,p_.center.z))) for p_ in so.data.polygons)<0: so.data.flip_normals(); T=tree(so)
W=pushout(T,V,[I],.0045,it=15,edge=False,keep=np.r_[fix,I[0],I[-1]])
np.savez(R+f'tmp/{name}_0.npz',P=W,F=Fc,I=I)
D=co.dickey(nF,frontsurf(Tb)); nz,nx=D.shape[:2]; DF=co.grid_faces(np.arange(nz*nx).reshape(nz,nx)); np.savez(R+f'tmp/{name}_dk.npz',P=D.reshape(-1,3),F=DF)
for q_ in(so,): 
    q_.modifiers.new('碰撞','COLLISION'); c=q_.collision; c.thickness_outer=.001; c.thickness_inner=.001; c.cloth_friction=8; c.use_culling=False
o=mesh('领',W,Fc); g=o.vertex_groups.new(name='固定'); g.add(fix.tolist(),1,'REPLACE'); g.add(np.r_[I[0],I[-1]].tolist(),1,'REPLACE')
m_=o.modifiers.new('布料','CLOTH'); s=m_.settings; q=m_.collision_settings; s.quality=int(K['q']); s.mass=K['mass']; s.air_damping=K['air']; s.bending_model='ANGULAR'
s.tension_stiffness=K['ten']; s.compression_stiffness=K['com']; s.shear_stiffness=K['she']; s.bending_stiffness=K['ben']; s.tension_damping=s.compression_damping=s.shear_damping=5; s.vertex_group_mass='固定'; s.pin_stiffness=50
q.use_collision=True; q.distance_min=.003; q.collision_quality=3; q.friction=8; q.use_self_collision=False
sc=bpy.context.scene; t1=int(K['t1']); sc.frame_end=t1; m_.point_cache.frame_end=t1; prev=W; T0=time.time()
for f in range(1,t1+1):
    sc.frame_set(f)
    if f%10==0: p=P_of(o); print('帧',f,'%.1fs'%(time.time()-T0),'移动 %.2f'%(np.abs(p-prev).max()*1e3),flush=True); prev=p; Y=p[I]; Y=.5*(Y+Y[::-1]*(-1,1,1)); np.savez(R+f'tmp/{name}.npz',P=Y.reshape(-1,3),F=Fc,I=I)      # 左右取平均，领子保持对称
# 每个点离外缘的距离（毫米），画蓝线用；V 尖到后中左右对称
Y=Y.reshape(I.shape+(3,)); m=(I.shape[0]-1)//2; ed=np.empty(I.shape)
for sl in(slice(0,m+1),slice(m,2*m+1)):
    B=Y[sl][:,-1]; a_,b_=B[:-1],B[1:]
    for i in range(*sl.indices(I.shape[0])):
        for j in range(I.shape[1]):
            q_=Y[i,j]; ab=b_-a_; t=np.clip(((q_-a_)*ab).sum(1)/((ab*ab).sum(1)+1e-12),0,1); d1=np.linalg.norm(a_+ab*t[:,None]-q_,axis=1).min(); ed[i,j]=min(ed[i,j],d1) if i==m and sl.start==m else d1
np.save(R+f'tmp/{name}_edge.npy',(ed*1000).ravel())
