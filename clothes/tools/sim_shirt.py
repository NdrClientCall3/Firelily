# step05-06 上衣布料模拟：零重力缝合 → 放重力。blender -b -P sim_shirt.py -- 名字 键=值 ...
import sys,time; sys.path.insert(0,'G:/Firelily_game/model3d/clothes/tools'); from lib import *; import pattern as pt, fit
a=args(); name=a[0]; K=dict(mass=.3,ten=60,com=60,she=20,ben=80,sew=15,fr=6,dist=.0066,t0=15,t1=24,q=8,air=1,self=0,sm=.10,gr=.000006,G=.03,seed=.022,back=.026,side=.003)
if not __import__('fit').OLD: K.update(back=.006,seed=.012)
Q={}
if pt.STYLE=='tee': K.update(seed=0,side=0,back=0)
if pt.STYLE=='tee' and pt.N_: K.update(ben=22,G=.22,t1=60,gr=.00001,sm=.04,fr=15)
for s in a[1:]:
    k,v=s.split('='); v=float(v)
    if k in K: K[k]=v
    else: Q[k]=type(pt.STY[k])(v) if k in pt.STY else v
P=pt.auto(**Q)
clear(); cd=np.load(BD+'col_top.npz'); import skirt as sk; Pb,Fb=sk.band(inset=.0055)
sp=R+f"tmp/{name.replace('tee','shorts')}_m.npz"
if pt.STYLE=='tee' and pt.N_ and os.path.exists(sp):                        # 白短袖搭在白短裤外面：碰撞用短裤（往里收 4 毫米）
    q_=np.load(sp); t_=mesh('短裤碰撞',q_['P'],q_['F']); t_.data.calc_loop_triangles(); Nn=np.array([v_.normal[:] for v_ in t_.data.vertices]); c_=q_['P'].mean(0); Nn*=np.sign((Nn[:,:2]*(q_['P']-c_)[:,:2]).sum()); Pb,Fb=q_['P']-Nn*(.004+.004*np.clip((q_['P'][:,2]-.925)/.02,0,1))[:,None],q_['F']; r_=np.load(sp.replace('_m.npz','_band.npz')); B_=r_['P'].copy(); cb=B_[:,:2].mean(0); e_=B_[:,:2]-cb; l_=np.linalg.norm(e_,axis=1); B_[:,:2]=cb+e_*((l_-.0042)/l_)[:,None]; Fb=np.r_[Fb,r_['F']+len(Pb)]; Pb=np.r_[Pb,B_]; bpy.data.objects.remove(t_)
n0=len(cd['P']); b=mesh('碰撞体',np.r_[cd['P'],Pb],[list(f) for f in cd['F']]+[[n0+i for i in f] for f in Fb],col=(.5,.48,.47,1)); V,F,S,ID=pt.build(P); T0=tree(b); pin=pt.pins(P,ID); W=pushout(T0,pt.wrap(P,V,ID,frontsurf(T0)),list(ID.values()),.0078,keep=pin,sew=S); 
if K['seed']:
    I=ID['F']; x,z=W[I][...,0],W[I][...,2]; r=np.clip((1.09-z)/.10,0,1); W[I,1]-=K['seed']*r*sum(np.exp(-((x-x0-(z-.957)*sl)/w)**2)*h for x0,w,h,sl in((.027,.015,1,-.16),))
    dg=lambda X,Z,w:sum(np.exp(-(((Z-1.012)-(sx*X-.072)*1.15)/w)**2)*np.clip((sx*X-.035)/.02,0,1)*np.clip((.115-sx*X)/.02,0,1) for sx in(1,-1))
    W[I,1]-=K['side']*dg(x,z,.010)                                                            # 腋下斜到前下方的一道，左右都有
    I=ID['B']; x,z=W[I][...,0],W[I][...,2]; W[I,1]+=K['back']*np.exp(-((z-(.998+.022*(x/.075)**2))/.012)**2)*np.clip(1.5-np.abs(x)/.07,0,1)      # 后背那道浅弧：多留的垂量先聚在这里
W=isorelax(T0,W,V,F,S,pin,.0074,smooth=K['sm'],grav=K['gr'],it=2000)
if pt.STYLE=='tee' and pt.N_:                          # 腋下、腰侧、后腰的松褶，位置跟着腋下和腰走，左右不完全一样
    zw=fit.waist(); I=ID['B']; x,z=W[I][...,0],W[I][...,2]; W[I,1]-=.020*np.exp(-((z-zw-.012)/.045)**2)*np.clip(1.35-np.abs(x)/.085,0,1); I=ID['F']; x,z=W[I][...,0],W[I][...,2]; W[I,1]+=.005*np.exp(-((z-zw)/.045)**2)*np.clip(1.35-np.abs(x)/.085,0,1)      # 顺着后腰凹进去，侧面看得出背和腰的弧
    fF,fB=pt.tee_folds(P); fr=np.zeros(len(W)); [fr.__setitem__(ID[k_].ravel(),v_) for k_,v_ in(('F',1),('B',2))]; W=folds(W,(fr==1)*1.,P['YC'],fF); W=folds(W,(fr==2)*1.,P['YC'],fB); a_,b_=S.T; m_=.5*(W[a_]+W[b_]); ss=(fr[a_]>0)&(fr[b_]>0); W[a_[ss]]=m_[ss]; W[b_[ss]]=m_[ss]
b.modifiers.new('碰撞','COLLISION'); c=b.collision; c.thickness_outer=.001; c.thickness_inner=.004; c.cloth_friction=K['fr']; c.use_culling=False; c.damping=.5
o=mesh('上衣布料',W,F,S); gv=o.vertex_groups.new(name='钉'); gv.add([int(i) for i in pin],1,'REPLACE')      # W 的边长已收回到平片长度
m=o.modifiers.new('布料','CLOTH'); s=m.settings; q=m.collision_settings
s.quality=int(K['q']); s.mass=K['mass']; s.air_damping=K['air']; s.bending_model='ANGULAR'
s.tension_stiffness=K['ten']; s.compression_stiffness=K['com']; s.shear_stiffness=K['she']; s.bending_stiffness=K['ben']
s.tension_damping=s.compression_damping=5; s.shear_damping=5; s.bending_damping=.5
s.vertex_group_mass='钉'; s.pin_stiffness=20; s.use_sewing_springs=True; s.sewing_force_max=K['sew']; s.shrink_min=0
q.use_collision=True; q.distance_min=K['dist']-.001; q.collision_quality=3; q.friction=5; q.use_self_collision=bool(K['self']); q.self_distance_min=.002
t0,t1=int(K['t0']),int(K['t1']); g=s.effector_weights
for f,w in((1,0),(t0-5,0),(t0+5,1)): g.gravity=w*K['G']; g.keyframe_insert('gravity',frame=f)
sc=bpy.context.scene; sc.frame_start=1; sc.frame_end=t1; m.point_cache.frame_end=t1; sc.gravity=(0,0,-9.81)
T=time.time(); out={}; prev=None
for f in range(1,t1+1):
    sc.frame_set(f)
    if f==5 or (f>t0 and f%20==0) or f==t1:
        p=P_of(o)
        d=np.linalg.norm(p[S[:,0]]-p[S[:,1]],axis=1); out[f'f{f}']=p; print('帧',f,'%.1fs'%(time.time()-T),'缝口均/最大 %.1f %.1f mm'%(d.mean()*1e3,d.max()*1e3),'移动 %.2f mm'%(0 if prev is None else np.abs(p-prev).max()*1e3),'z',p[:,2].min().round(3),p[:,2].max().round(3),flush=True); prev=p; np.savez(R+f'tmp/{name}.npz',P=p,F=F,S=S,V0=V,W=W,mid=out.get('f5',p),nd=P['ND'],**{'id_'+k:v for k,v in ID.items()})
