# step05-06 上衣布料模拟：零重力缝合 → 放重力。blender -b -P sim_shirt.py -- 名字 键=值 ...
import sys,time; sys.path.insert(0,'G:/Firelily_game/model3d/clothes/tools'); from lib import *; import pattern as pt
a=args(); name=a[0]; K=dict(mass=.3,ten=60,com=60,she=20,ben=8,sew=10,fr=6,dist=.006,t0=50,t1=150,q=8,air=1,self=0); Q={}
for s in a[1:]:
    k,v=s.split('='); v=float(v)
    if k in K: K[k]=v
    else: Q[k]=type(pt.STY[k])(v) if k in pt.STY else v
P=pt.auto(**Q)
clear(); cd=np.load(BD+'col_top.npz'); import skirt as sk; Pb,Fb=sk.band(); n0=len(cd['P']); b=mesh('碰撞体',np.r_[cd['P'],Pb],[list(f) for f in cd['F']]+[[n0+i for i in f] for f in Fb],col=(.5,.48,.47,1)); V,F,S,ID=pt.build(P); T0=tree(b); pin=pt.pins(P,ID); W=pushout(T0,pt.wrap(P,V,ID,frontsurf(T0)),list(ID.values()),.0075,keep=pin,sew=S); W=isorelax(T0,W,V,F,S,pin,.0072)
b.modifiers.new('碰撞','COLLISION'); c=b.collision; c.thickness_outer=.001; c.thickness_inner=.004; c.cloth_friction=K['fr']; c.use_culling=False; c.damping=.5
o=mesh('上衣布料',V,F,S); N0=12; restclip(o,W,pin,N0)      # 静止长度=平片；先整片搬到身体周围，再松开缝合
m=o.modifiers.new('布料','CLOTH'); s=m.settings; q=m.collision_settings
s.quality=int(K['q']); s.mass=K['mass']; s.air_damping=K['air']; s.bending_model='ANGULAR'
s.tension_stiffness=K['ten']; s.compression_stiffness=K['com']; s.shear_stiffness=K['she']; s.bending_stiffness=K['ben']
s.tension_damping=s.compression_damping=5; s.shear_damping=5; s.bending_damping=.5
s.vertex_group_mass='钉'; s.pin_stiffness=20; s.use_sewing_springs=True; s.sewing_force_max=K['sew']; s.shrink_min=0
q.use_collision=True; q.distance_min=K['dist']-.001; q.collision_quality=3; q.friction=5; q.use_self_collision=bool(K['self']); q.self_distance_min=.002
t0,t1=int(K['t0']),int(K['t1']); g=s.effector_weights
for f,w in((1,0),(t0,0),(t0+15,1)): g.gravity=w; g.keyframe_insert('gravity',frame=f)
q.use_collision=bool(int(os.environ['CC'])); sc=bpy.context.scene; sc.frame_start=1; sc.frame_end=t1; m.point_cache.frame_end=t1; sc.gravity=(0,0,-9.81)

def stat(p,V,ID):
    for k in('F','B','SFL'):
        I=ID[k]; r=lambda a,b:np.percentile(np.linalg.norm(p[a]-p[b],axis=-1)/np.linalg.norm(V[a]-V[b],axis=-1),[5,50,95]).round(3); print('   边比',k,'行间',r(I[1:],I[:-1]),'列间',r(I[:,1:],I[:,:-1]))
T=time.time(); out={}; prev=None
for f in range(1,23):
    sc.frame_set(f)
    if f>9:
        p=P_of(o)
        d=np.linalg.norm(p[S[:,0]]-p[S[:,1]],axis=1); out[f'f{f}']=p; print('帧',f,'%.1fs'%(time.time()-T),'缝口均/最大 %.1f %.1f mm'%(d.mean()*1e3,d.max()*1e3),'移动 %.2f mm'%(0 if prev is None else np.abs(p-prev).max()*1e3),'z',p[:,2].min().round(3),p[:,2].max().round(3),flush=True); prev=p; stat(p,V,ID); dv=np.linalg.norm(p-W,axis=1); print('   各片位移 均/大',{k:(round(dv[v].mean()*1e3,1),round(dv[v].max()*1e3,1)) for k,v in ID.items()},flush=True)
