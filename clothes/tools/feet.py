# 鞋袜成形并看图：-- 输出名
import sys; sys.path.insert(0,'G:/Firelily_game/model3d/clothes/tools'); from lib import *; import shoe as sh
a=args(); n=a[0]; clear(); d=np.load(BD+'body.npz'); v,f,p=d['v'],d['f'],d['part']; k=np.isin(p,(7,8))&(v[:,0]>0)&(v[:,2]<.30); u=np.where(k)[0]; mp=np.full(len(v),-1); mp[u]=np.arange(len(u)); ff=mp[f[k[f].all(1)]]
o=mesh('脚',v[u],ff); bpy.context.view_layer.objects.active=o
import bmesh
def solid(last):
    """抹掉脚趾缝的实心脚；last=True 时再加圆鼓的鞋头，当鞋楦"""
    q=mesh('脚',v[u],ff); bm=bmesh.new(); bm.from_mesh(q.data); bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary],sides=0)
    if last:
        q8=v[u][v[u][:,2]<.05]; y0=q8[:,1].min(); tz=q8[q8[:,1]<y0+.05]; cx=.5*(tz[:,0].min()+tz[:,0].max()); hw=.5*np.ptp(tz[:,0])
        for dy,dz,rx,ry,rz in((.036,.016,hw*.93,.0385,.0270),(.066,.017,hw*.95,.050,.0290)):
            bmesh.ops.create_uvsphere(bm,u_segments=32,v_segments=20,radius=1,matrix=Matrix.Translation((cx,y0+dy,dz))@Matrix.Diagonal((rx,ry,rz,1)))
    bm.to_mesh(q.data); bm.free(); r=q.modifiers.new('r','REMESH'); r.mode='VOXEL'; r.voxel_size=.0035; s=q.modifiers.new('s','SMOOTH'); s.factor=.5; s.iterations=12
    m=q.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); P=np.array([x.co[:] for x in m.vertices]); F=[p_.vertices[:] for p_ in m.polygons]; b=mesh('实心',P,F)
    if sum(q_.normal.dot(q_.center-Vector(P[P[:,2]<.1].mean(0))) for q_ in b.data.polygons if q_.center.z<.1)<0: b.data.flip_normals()
    t=tree(b); bpy.data.objects.remove(q); bpy.data.objects.remove(b); return P,t
P,Ts=solid(False); PL,T=solid(True); bpy.data.objects.remove(o)
def ray(o_,d_): h=Ts.ray_cast(Vector(o_),Vector(d_)); return np.array(h[0]) if h[0] else None
SV,SF=sh.sock(P,ray)
def push(Q,gap,exact=False):
    D,N=sdist(T,Q); m=(D<gap)|exact; Q=Q.copy(); Q[m]+=N[m]*(gap-D[m])[:,None]; return Q
(HV,HF),(S,m_),mouth=sh.shoe(P,push)
# 带子贴到脚背外固定距离，两端塞在鞋面外侧
Q=S[:,:3]; D,N=sdist(T,Q); B=Q+N*(S[:,3]+.0034-D)[:,None]; B=B.reshape(-1,4,3)
for _ in range(3): B[1:-1]=.25*B[:-2]+.5*B[1:-1]+.25*B[2:]
e=np.minimum(np.arange(m_+1),m_-np.arange(m_+1))/2.; 
c=B.mean(1); 
I=np.arange((m_+1)*4).reshape(-1,4); J=np.roll(I,-1,1); BF=np.stack([I[:-1],J[:-1],J[1:],I[1:]],-1).reshape(-1,4); BF=np.r_[BF,[I[0][::-1],I[-1]]]
np.savez(R+f'tmp/{n}.npz',sockV=SV,sockF=SF,shoeV=HV,shoeF=HF,strapV=B.reshape(-1,3),strapF=BF)
body((1,8)); print('面数 袜%d 鞋%d 带%d（单脚）'%(len(SF),len(HF),len(BF)))
for sx in(1,-1):
    for nm,V_,F_,cr in(('袜',SV,SF,0),('鞋',HV,HF,0),('带',B.reshape(-1,3),BF,0)):
        q=mesh(nm+('L' if sx>0 else 'R'),V_*(sx,1,1),F_ if sx>0 else F_[:,::-1]); w=q.modifiers.new('s','SUBSURF'); w.levels=w.render_levels=2
        if 'wire' in a and sx>0: wireobj(q,.0003)
bpy.ops.wm.save_as_mainfile(filepath=R+f'tmp/{n}.blend'); setup()
c=(.09,-.055,.07)
for i,(az,el,cc,h) in enumerate([(0,0,(0,0,.1),.26),(35,15,c,.24),(90,0,c,.24),(180,0,(0,0,.1),.26),(-90,0,c,.24),(0,60,c,.24),(200,20,c,.24)]): cam(az,el,cc,h,560,480,out=R+f'tmp/f{i}.png')
