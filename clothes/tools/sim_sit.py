# 坐下的裙子：一层光滑的布。先按“绷在腿面和凳面上”摆好（从腰到摆，每一列是搭在支撑物上的紧绳），再放进布料模拟落稳，最后抹顺。
# 身体取网页坐下过程的四个时刻（sit1 刚蹲、sit2 快坐到、sit3 坐实还前倾、sit 坐直）。存 tmp/sit_grid.npz：布面（世界坐标）和骨盆位置；sit_shape.py 再把褶贴上去做成形变
import sys,json,time; sys.path.insert(0,'G:/Firelily_game/model3d/clothes/tools'); from lib import *; import skirt as sk, fit
K=dict(nu=108,nt=40,mass=.12,ten=40,com=40,she=10,ben=4,dist=.0046,hold=36,q=7,fr=4,G=.35,sim=1)
for s in args():
    if '=' not in s: continue
    k,v=s.split('='); K[k]=float(v)
nu,nt=int(K['nu']),int(K['nt']); M3='G:/Firelily_game/model3d/'
WP=json.load(open(R+'tmp/webpose.json'))['skirt']; FR=WP['F']; box=WP['seat']; COR=json.load(open(M3+'body3/bind/correctives.json',encoding='utf8'))['keys']
bpy.ops.wm.open_mainfile(filepath=M3+'body3/火莉莉_身体_已绑定.blend'); ar=bpy.data.objects['骨架']; bo=bpy.data.objects['身体_正式']; bo.hide_viewport=False; bo.hide_set(False); [setattr(m_,'show_viewport',True) for m_ in bo.modifiers]; Q=__import__('mathutils').Quaternion
exec(open(R+'tools/webpose.py',encoding='utf8').read())
rest=np.array([v.co[:] for v in bo.data.vertices]); at=np.array([v.value for v in bo.data.attributes['part'].data]) if bo.data.attributes.get('part') else None; F=np.array([p.vertices[:] for p in bo.data.polygons]); gn=[g.name for g in bo.vertex_groups]; arm=np.zeros(len(rest))
for v in bo.data.vertices:
    for g in v.groups:
        if gn[g.group][:4] in('uarm','farm','hand') or gn[g.group][:3] in('ftw','th1','th2','th3','ix1','ix2','ix3','md1','md2','md3','rg1','rg2','rg3','lt1','lt2','lt3'): arm[v.index]+=g.weight
ok=(arm<.3)&(rest[:,2]<1.16)&(rest[:,2]>.18); f=F[ok[F].all(1)]; u_=np.unique(f); mp=np.full(len(rest),-1); mp[u_]=np.arange(len(u_)); f=mp[f]
ts=dict(half=11,lean=16,rise=21,sit=27); B={}; HM={}; JW={}
for n_,i in ts.items(): pose_web(ar,FR[i],COR); B[n_]=posed(bo)[u_]; HM[n_]=np.array(ar.pose.bones['hips'].matrix@ar.data.bones['hips'].matrix_local.inverted()); JW[n_]={k:np.array(ar.pose.bones[k].head) for k in('thighL','thighR','shinL','shinR','footL')}
WG=np.zeros(len(rest)); gl=[i for i,n in enumerate(gn) if n[:5] in('thigh','shinL','shinR') or n[:4]=='shin']
for v in bo.data.vertices:
    for g in v.groups:
        if g.group in gl: WG[v.index]+=g.weight
WG=WG[u_]                                   # 腿的权重：支撑面只算腿，不算肚子
clear(); sk.smooth_prof(); x0,x1=np.array(box[0]),np.array(box[1]); SZ=float(x1[1]); BX=(x0[0],x1[0],-x1[2],-x0[2]); uu=np.arange(nu)/nu; c=np.array(fit._h['c'],float); p,L=sk.ring(sk.ZW); q0,_=sk.at(p,L,uu); A=np.arctan2(q0[:,0]-c[0],-(q0[:,1]-c[1])); order=np.argsort(A); print('凳面',round(SZ,3),np.round(BX,3))
from mathutils.bvhtree import BVHTree
I=np.arange((nt+1)*nu).reshape(nt+1,nu); J=np.roll(I,-1,1); CF=np.stack([I[:-1],I[1:],J[1:],J[:-1]],-1).reshape(-1,4); out={}
sm=lambda x:(lambda t:t*t*(3-2*t))(np.clip(x,0,1))
def ringsm(X,n,k=.5):
    for _ in range(n): X=X*(1-k)+k*.5*(np.roll(X,1,0)+np.roll(X,-1,0))
    return X
for nm in ts:
    P=B[nm]; M=HM[nm]; leg=WG>.5; lf=f[(leg|(rest[u_][:,2]<.905))[f].all(1)]; TL=BVHTree.FromPolygons(P.tolist(),lf.tolist()); TB=BVHTree.FromPolygons(P.tolist(),f.tolist()); W=np.c_[q0,np.full(nu,sk.ZW)]@M[:3,:3].T+M[:3,3]
    hipj=.5*(JW[nm]['thighL']+JW[nm]['thighR']); kn=.5*(JW[nm]['shinL']+JW[nm]['shinR']); fw=kn-hipj; tl=np.linalg.norm(fw); fw/=tl; seated=np.clip((SZ+.10-hipj[2]+.02)/.04,0,1) if nm else 0.
    # 支撑高度：腿面和凳面从上往下量；腿外侧稍微放宽一点（.006），布不勒着腿
    def sup(x,y):
        h=TL.ray_cast(Vector((x,y,1.2)),Vector((0,0,-1)))[0]; z=h.z+.007 if h else -9
        if BX[0]+.004<x<BX[1]-.004 and BX[2]+.004<y<BX[3]-.004: z=max(z,SZ+.004)
        return z
    leg_v=P[leg]; near=lambda y:leg_v[np.abs(leg_v[:,1]-y)<.012]
    print(nm,'膝',kn.round(3),'胯',hipj.round(3),'腿',leg_v.min(0).round(3),leg_v.max(0).round(3),len(leg_v))
    yk=kn[1]; front=leg_v[leg_v[:,2]>kn[2]-.03][:,1].min(); wk=np.abs(leg_v[(np.abs(leg_v[:,1]-yk)<.05)&(leg_v[:,2]>kn[2]-.02)][:,0]).max(); hipw=np.abs(P[:,0][(np.abs(P[:,1]-hipj[1])<.05)]).max(); top=sup(.06,kn[1]+.03)
    yb=P[:,1][(P[:,2]<hipj[2]+.05)|(rest[u_][:,2]<.86)].max()
    # 摆边的俯视形：膝前一条圆角的边，顺着大腿外侧往后，绕过臀后
    e_side=.050; K_=[(0,front-.010),(wk*.55,front-.010),(wk+.004,front+.016),(wk+.020,front+.075),(wk+e_side,yk+(hipj[1]-yk)*.45),(hipw+e_side+.012,hipj[1]-.03),(hipw+e_side+.006,hipj[1]+.055),(hipw*.72,yb+.085),(0,yb+.100)]
    from collar import crv; C=crv(np.array(K_),200,3); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]
    # 每一列落在摆边的哪里：腰上的方位 → 摆边弧长；前面分得稀一点（布在膝前是展开的）
    wv=np.interp(np.abs(A)/np.pi,[0,.25,.5,.75,1],[0,.33,.60,.82,1]); hx=np.interp(wv*l[-1],l,C[:,0])*np.sign(A); hy=np.interp(wv*l[-1],l,C[:,1]); hz=np.empty(nu)
    for i in range(nu):
        x,y=hx[i],hy[i]; on=BX[0]+.004<x<BX[1]-.004 and BX[2]+.004<y<BX[3]-.004; f_=sm((front+.062-y)/.055); hang=(top-.068)*f_+(SZ+.004)*(1-f_)                  # 膝前垂下近 7 厘米，两侧一直盖到大腿底
        if nm=='half': on=False; hang=hang*f_+max(SZ+.003,W[i,2]-.30)*(1-f_) if f_<1 else hang        # 半空中：两侧和后面照裙长往下垂
        hz[i]=SZ+.0025 if on else hang
    if nm=='half': k_=sm((np.abs(A)-1.0)/.8); hx=hx*(1-k_)+(W[:,0]*1.62)*k_; ye=np.where(W[:,1]>W[:,1].mean(),W[:,1].mean()+(W[:,1]-W[:,1].mean())/np.ptp(W[:,1])*2*(yb+.045-W[:,1].mean()),W[:,1]+.02); hy=hy*(1-k_)+ye*k_
    H=np.c_[hx,hy,hz]; H=ringsm(H,3)
    # 每一列：从腰到摆的紧绳
    G=np.empty((nt+1,nu,3)); 
    for i in range(nu):
        s=np.linspace(0,1,81); x=W[i,0]+(H[i,0]-W[i,0])*s; y=W[i,1]+(H[i,1]-W[i,1])*s; d=np.hypot(H[i,0]-W[i,0],H[i,1]-W[i,1])+1e-6; z=np.array([sup(a,b) for a,b in zip(x,y)]); z[0]=W[i,2]; z[-1]=H[i,2]; z[1:4]=-9; z[-3:-1]=np.minimum(z[-3:-1],H[i,2]+.03)
        hull=[0]
        for k in range(1,81):
            while len(hull)>1 and (z[hull[-1]]-z[hull[-2]])*(s[k]-s[hull[-2]])<=(z[k]-z[hull[-2]])*(s[hull[-1]]-s[hull[-2]]): hull.pop()
            hull.append(k)
        zz=np.interp(s,s[hull],z[hull]); on=nm!='half' and BX[0]+.004<H[i,0]<BX[1]-.004 and BX[2]+.004<H[i,1]<BX[3]-.004
        if on: k_=.80; e_=np.interp(s*1.0,[0,k_,1],[0,1,1]); za=np.interp(np.clip(s/k_,0,1),s,zz); w_=sm((s-.35)/.4); zz=zz*(1-w_)+np.maximum(za,z)*w_; zz[s>k_]=np.maximum(SZ+.0025,z[s>k_]*(z[s>k_]>0))      # 最后一截平铺在凳面上
        q=np.c_[x,y,zz]; r=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; t=np.linspace(0,r[-1],nt+1); G[:,i]=np.stack([np.interp(t,r,q[:,k]) for k in range(3)],1)
    def clear_(G,gap):
        X=G.reshape(-1,3).copy()
        for i,v in enumerate(X):
            if i<2*nu: continue
            h=TB.find_nearest(Vector(v),.05)
            if h[0] is not None:
                n=h[1]; dd=(Vector(v)-h[0]).dot(n)
                if dd<gap: X[i]=v+np.array(n)*(gap-dd)
            if BX[0]<X[i,0]<BX[1] and BX[2]<X[i,1]<BX[3]: X[i,2]=max(X[i,2],SZ+.0025)
        return X.reshape(G.shape)
    def smooth_(G,n):
        for _ in range(n): Y=G.copy(); Y[1:-1]=.5*G[1:-1]+.125*(G[2:]+G[:-2]+np.roll(G,1,1)[1:-1]+np.roll(G,-1,1)[1:-1]); Y[-1]=.6*G[-1]+.2*(np.roll(G[-1],1,0)+np.roll(G[-1],-1,0)); Y[0]=G[0]; G=Y
        return G
    for _ in range(6): G=clear_(smooth_(G,6),.0055)
    if K['sim']:
        clear(); sc=bpy.context.scene; o=mesh('布',G.reshape(-1,3),CF); g=o.vertex_groups.new(name='腰'); g.add(I[:2].ravel().tolist(),1,'REPLACE'); b=mesh('身体',P,f)
        import bmesh; bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1)
        for v in bm.verts: v.co=((v.co.x)*(BX[1]-BX[0])+(BX[0]+BX[1])/2,v.co.y*(BX[3]-BX[2])+(BX[2]+BX[3])/2,(v.co.z+.5)*.30+SZ-.30)
        bmesh.ops.bevel(bm,geom=[e for e in bm.edges],offset=.016,segments=4,affect='EDGES',profile=.5); me=bpy.data.meshes.new('凳'); bm.to_mesh(me); st=bpy.data.objects.new('凳',me); sc.collection.objects.link(st)
        for ob,ou in((b,.001),(st,.0008)): ob.modifiers.new('碰撞','COLLISION'); cc=ob.collision; cc.thickness_outer=ou; cc.thickness_inner=.01; cc.cloth_friction=K['fr']; cc.use_culling=False; cc.damping=.6
        m=o.modifiers.new('布料','CLOTH'); s=m.settings; q=m.collision_settings; s.quality=int(K['q']); s.mass=K['mass']; s.air_damping=3; s.bending_model='ANGULAR'; s.vertex_group_mass='腰'; s.pin_stiffness=50
        s.tension_stiffness=K['ten']; s.compression_stiffness=K['com']; s.shear_stiffness=K['she']; s.bending_stiffness=K['ben']; s.tension_damping=s.compression_damping=s.shear_damping=12; s.bending_damping=2
        q.distance_min=K['dist']; q.collision_quality=3; q.friction=K['fr']; q.use_self_collision=False; s.effector_weights.gravity=K['G']; N=int(K['hold']); sc.frame_end=N; m.point_cache.frame_end=N; T=time.time()
        for F_ in range(1,N+1): sc.frame_set(F_)
        X=P_of(o).reshape(G.shape); print(nm,'落稳 %.0fs 最多挪 %.1f mm'%(time.time()-T,np.linalg.norm(X-G,axis=-1).max()*1e3),flush=True); G=X
    mi_=np.array([np.argmin(np.abs(np.angle(np.exp(1j*(A+a))))) for a in A]); G=.5*(G+G[:,mi_]*(-1,1,1))                          # 左右取平均
    for _ in range(3): G=clear_(smooth_(G,4),.0055)
    out[nm]=G; out['H_'+nm]=M; out['B_'+nm]=P; print(nm,'布 x %.3f y %.3f..%.3f z %.3f..%.3f 膝前 %.3f 腿面 %.3f'%(G[...,0].max(),G[...,1].min(),G[...,1].max(),G[...,2].min(),G[...,2].max(),front,top),flush=True)
np.savez(R+'tmp/sit_grid.npz',I=I,F=CF,bf=f,box=np.array(BX+(SZ,)),uu=uu,**out); print('存好')
for k,nm in enumerate(ts):
    clear(); o=mesh('布',out[nm].reshape(-1,3),CF,col=(.62,.62,.63,1)); b=mesh('身体',B[nm],f,col=(.5,.48,.47,1)); w=o.modifiers.new('s','SUBSURF'); w.levels=w.render_levels=1
    st=mesh('凳',[(x,y,z) for z in(SZ-.3,SZ) for y in BX[2:] for x in BX[:2]],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(1,5,7,3),(3,7,6,2),(2,6,4,0)],smooth=False,col=(.45,.42,.38,1)); setup()
    for i,(az,el) in enumerate(((0,0),(35,0),(90,0),(145,0),(35,35)) if 'look' in args() else ()): cam(az,el,(0,.20,.50),.66,560,460,out=R+f'tmp/ss{k}_{i}.png')
