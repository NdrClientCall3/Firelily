# 白短裤：摆位→布料→收尾。-- 名字 [键=值]
import sys,time; sys.path.insert(0,'G:/Firelily_game/model3d/clothes/tools'); from lib import *; import shorts as st
a=args(); name=a[0]; K=dict(sm=.12,gr=.000004,it=1200,ben=60,t1=22,G=.05,gap=.0064,soft=0)
if not __import__('fit').OLD: K.update(soft=1,ben=10,t1=60,G=.5,sm=.03,gr=.00001); 
for s in a[1:]: k,v=s.split('='); K[k]=float(v)
clear(); cd=np.load(BD+'col_all.npz'); b=mesh('碰撞体',cd['P'],cd['F']); T=tree(b); P=st.auto(); print('短裤 裆 %.3f 裤口 %s 腰 %s 胯 %s'%(P['ZC'],np.round(P['leg'],3),np.round(P['waist'],3),np.round(P['hip'],3)))
V,F,S,ID,W0=st.build(P); W0=st.legs(P,W0,ID,W0[:,2].copy(),P['GAP'],P.get('FL',0))
if K['soft']:                                       # 裆上下两段接起来的地方抹顺，不留横印
    a_,b_=P['NL']-6,P['NL']+7
    for k_ in ID:
        G_=W0[ID[k_]].copy()
        for _ in range(16): m_=.5*G_[a_:b_]+.25*(G_[a_-1:b_-1]+G_[a_+1:b_+1]); m_[:,0]=G_[a_:b_,0]; m_[:,1]=.5*m_[:,1]+.5*G_[a_:b_,1]; G_[a_:b_]=m_
        W0[ID[k_]]=G_
low=np.unique(np.concatenate([ID[k_][:P['NL']+1].ravel() for k_ in ID])); pin=np.unique(np.r_[st.pins(P,ID),[] if K['soft'] else low]).astype(int);
# 裤腿是直筒，形状直接定；裆以上让布自己落
W=pushout(T,W0,list(ID.values()),.0074,it=14,keep=pin,sew=S); W=isorelax(T,W,V,F,S,pin,.0072,smooth=K['sm'],grav=K['gr'],it=int(K['it']))
if K['soft']:                                       # 裆两侧、臀下的松褶
    f1,f2=st.fold_lines(P); fr=np.zeros(len(W)); [fr.__setitem__(ID[k_].ravel(),1 if k_[0]=='F' else 2) for k_ in ID]; W=folds(W,(fr==1)*1.,P['yc'],f1); W=folds(W,(fr==2)*1.,P['yc'],f2); a_,b_=S.T; m_=.5*(W[a_]+W[b_]); W[a_]=m_; W[b_]=m_
b.modifiers.new('碰撞','COLLISION'); c=b.collision; c.thickness_outer=.001; c.thickness_inner=.004; c.cloth_friction=5; c.use_culling=False
o=mesh('短裤布料',W,F,S); g=o.vertex_groups.new(name='钉'); g.add([int(i) for i in pin],1,'REPLACE'); m=o.modifiers.new('布料','CLOTH'); s=m.settings; q=m.collision_settings
s.quality=8; s.mass=.3; s.air_damping=1; s.bending_model='ANGULAR'; s.tension_stiffness=s.compression_stiffness=60; s.shear_stiffness=20; s.bending_stiffness=K['ben']; s.vertex_group_mass='钉'; s.pin_stiffness=20; s.use_sewing_springs=True; s.sewing_force_max=15
q.distance_min=.0056; q.collision_quality=3; q.friction=5; q.use_self_collision=False; s.effector_weights.gravity=K['G']; sc=bpy.context.scene; t1=int(K['t1']); sc.frame_end=t1; m.point_cache.frame_end=t1
for f in range(1,t1+1): sc.frame_set(f)
X=P_of(o); rt=merge_map(S,len(X)); cnt=np.bincount(rt,minlength=len(X)); X=np.stack([np.bincount(rt,X[:,k],len(X)) for k in range(3)],1)/np.maximum(cnt,1)[:,None]; F2=np.array([f for f in rt[F] if len(set(f))==4]); u=np.unique(F2); mp=np.full(len(X),-1); mp[u]=np.arange(len(u)); X=X[u]; F2=mp[F2]; M=len(X); lw=np.zeros(M,bool); lw[mp[rt[low]]]=not K['soft']
E=np.unique(np.sort(np.r_[F2[:,[0,1]],F2[:,[1,2]],F2[:,[2,3]],F2[:,[3,0]]],1),axis=0); A,B=E.T; dg=np.bincount(A,minlength=M)+np.bincount(B,minlength=M); um=lambda Y:np.stack([np.bincount(A,Y[B,j],M)+np.bincount(B,Y[A,j],M) for j in range(3)],1)/dg[:,None]-Y
cnt=np.zeros(M); [np.add.at(cnt,F2[:,k],1) for k in range(4)]; bd=cnt<4; hold=X.copy()
for it in range(12): l=um(X); l2=um(l); l2[bd|lw]=0; X-=l2*.4
zc_=P['ZC']; near_=np.clip(1-np.abs(X[:,0])/.022,0,1)*np.clip(1-np.abs(X[:,2]-zc_)/.035,0,1)          # 裆底那一小块抹圆
for it in range(14 if K['soft'] else 0): X+=um(X)*(near_*.7)[:,None]
for it in range(4):
    D,N=sdist(T,X); k=np.abs(D)<K['gap']; k|=D<0; k&=~lw; X[k]+=N[k]*(K['gap']-D[k])[:,None]
np.savez(R+f'tmp/{name}_m.npz',P=X,F=F2,zc=P['ZC'],yc=P['yc'],leg=P['leg'],low=lw,**{'g_'+k_:mp[rt[ID[k_]]] for k_ in ID}); BP,BF=st.band(P); np.savez(R+f'tmp/{name}_band.npz',P=BP,F=BF); hem=X[mp[rt[ID['FL'][0]]]]; hb=X[mp[rt[ID['BL'][0]]]]; h=np.r_[hem,hb]; Tb=tree(body((5,))); D,_=sdist(Tb,h); print('短裤 离身体最近 %.1f mm；裤口离腿 %.1f..%.1f mm，宽 %.0f 高 %.3f..%.3f'%(np.abs(sdist(T,X)[0]).min()*1e3,np.abs(D).min()*1e3,np.abs(D).max()*1e3,np.ptp(h[:,0])*1e3,h[:,2].min(),h[:,2].max()))
