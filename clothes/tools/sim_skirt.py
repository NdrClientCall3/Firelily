# 裙子静止形：腰线固定，重力下垂。blender -b -P sim_skirt.py -- 名字 键=值
import sys,time; sys.path.insert(0,'G:/Firelily_game/model3d/clothes/tools'); from lib import *; import skirt as sk
a=args(); name=a[0]; K=dict(mass=.1,ten=60,com=60,she=20,ben=150,t1=60,q=8,air=2,self=1,dist=.0066,grav=1,sd=.0008,flare=sk.FL,h1=sk.H1)
corr=None
for s in a[1:]:
    k,v=s.split('=')
    if k=='corr': corr=v
    else: K[k]=float(v)
clear(); cd=np.load(BD+'col_all.npz'); b=mesh('碰撞体',cd['P'],cd['F']); b.modifiers.new('碰撞','COLLISION'); c=b.collision; c.thickness_outer=.001; c.thickness_inner=.004; c.cloth_friction=3; c.use_culling=False
sk.conf(K['flare'],K['h1']); V,F,I=sk.build()
if corr:      # 下摆修平（教程 C4）：按上一轮垂下来的长短，逐列改裙长
    z=np.load(R+f'tmp/{corr}.npz')['P'][I[-1],2]; k=(sk.ZW-sk.ZH)/(sk.ZW-z); n=sum(sk.SEG); k=np.convolve(np.r_[k[-n:],k,k[:n]],np.ones(2*n+1)/(2*n+1),'valid'); old=np.load(R+f'tmp/{corr}.npz'); k=k*(old['k'] if 'k' in old else 1); V[:,2]=sk.ZW+(V[:,2]-sk.ZW)*np.tile(k,len(I)); print('修长 %.3f..%.3f'%(k.min(),k.max()))
else: k=np.ones(I.shape[1])
o=mesh('裙片',V,F); g=o.vertex_groups.new(name='腰'); g.add(I[:2].ravel().tolist(),1,'REPLACE')
m=o.modifiers.new('布料','CLOTH'); s=m.settings; q=m.collision_settings
s.quality=int(K['q']); s.mass=K['mass']; s.air_damping=K['air']; s.bending_model='ANGULAR'; s.vertex_group_mass='腰'; s.pin_stiffness=50
s.tension_stiffness=K['ten']; s.compression_stiffness=K['com']; s.shear_stiffness=K['she']; s.bending_stiffness=K['ben']; s.tension_damping=s.compression_damping=s.shear_damping=5; s.bending_damping=.5
q.use_collision=True; q.distance_min=K['dist']-.001; q.collision_quality=3; q.friction=3; q.use_self_collision=bool(K['self']); q.self_distance_min=K['sd']; q.self_friction=2; s.effector_weights.gravity=K['grav']
sc=bpy.context.scene; t1=int(K['t1']); sc.frame_end=t1; m.point_cache.frame_end=t1; T=time.time(); prev=V
for f in range(1,t1+1):
    sc.frame_set(f)
    if f%10==0:
        p=P_of(o); r=p[I[-1]]; print('帧',f,'%.1fs'%(time.time()-T),'移动 %.2f'%(np.abs(p-prev).max()*1e3),'摆 x%.3f y%.3f..%.3f z%.3f..%.3f'%(r[:,0].max(),r[:,1].min(),r[:,1].max(),r[:,2].min(),r[:,2].max()),flush=True); prev=p; np.savez(R+f'tmp/{name}.npz',P=p,F=F,k=k)
