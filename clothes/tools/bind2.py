# 绑定和属性，一次做完：-- 结果名前缀 输出.blend    环境 BOUND=已绑定身体.blend BOBJ=身体对象 AOBJ=骨架对象 RIGJ=rig.json
# 身体的权重再修时，只要重跑这一条（bash b3.sh bind），所有衣服的权重、形变重新拷一遍。
# 每件一个对象，按 outfit.json 分件，自定义属性 wear 是件名；裙片、腰头、打底裤是一个对象，拆不开。
# 属性：_ON 描边方向×粗细，_SB 明暗偏置（.5 中性，0 是画死的影子），_BK 描边后推，_PN 代理法线；每点最多 4 根骨；上衣带 up/fw、裤类带 hip 修正形变
# 裙片、领后片、飘带跟骨链（chains.py），骨链写到 cloth_bones.json，骨头也加进这份骨架
import sys,os,json; sys.path.insert(0,'G:/Firelily_game/model3d/clothes/tools'); from lib import *; import shade,skirt as sk,bow,pattern as pt,shorts as st,chains as ch,lines as ln,sitkeys as sit,fit
from mathutils.bvhtree import BVHTree
a=args(); pre,out=a[:2]; BB=os.environ.get('BOUND','G:/Firelily_game/model3d/body3/火莉莉_身体_已绑定.blend'); BO=os.environ.get('BOBJ','身体_正式'); AO=os.environ.get('AOBJ','骨架'); L=lambda f:np.load(R+f'tmp/{pre}_{f}.npz',allow_pickle=True)
bpy.ops.wm.open_mainfile(filepath=BB); bo=bpy.data.objects[BO]; ar=bpy.data.objects[AO]; RIG=json.load(open(os.environ.get('RIGJ','G:/Firelily_game/model3d/body3/bind/rig.json'),encoding='utf8')); BWS0=None; bd_=np.load(BD+'body.npz'); S_=L('skirt_m')['P']; C_=L('collar'); so_=mesh('t0',L('shirt_m')['P'],L('shirt_m')['F']); TS0=tree(so_); BW_=bow.build(lambda x,z:(lambda y:y if y is not None else -.12)(frontsurf(TS0)(x,z))); bpy.data.objects.remove(so_)
CJ=ch.make(S_,BW_,C_['P'],C_['I'],bd_['v'],bd_['part'],RIG); json.dump(CJ,open(R+'cloth_bones.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
bpy.context.view_layer.objects.active=ar; ar.hide_set(False); ar.hide_viewport=False; bpy.ops.object.mode_set(mode='EDIT')
for c_ in CJ['chains'].values():
    for n_ in c_['nodes']: e_=ar.data.edit_bones.new(n_['name']); e_.head=n_['blender']['head']; e_.tail=n_['blender']['tail']; e_.parent=ar.data.edit_bones[n_['parent']]
bpy.ops.object.mode_set(mode='OBJECT'); bones=[b.name for b in ar.data.bones]; bi={b:i for i,b in enumerate(bones)}; me=bo.data; NB=len(bones)
BV=np.empty(len(me.vertices)*3); (me.shape_keys.key_blocks[0].data if me.shape_keys else me.vertices).foreach_get('co',BV); BV=BV.reshape(-1,3); BF=[tuple(p.vertices) for p in me.polygons]; gn=[g.name for g in bo.vertex_groups]; BW=np.zeros((len(BV),NB),'f')
for v in me.vertices:
    for g in v.groups:
        if gn[g.group] in bi: BW[v.index,bi[gn[g.group]]]=g.weight
BW/=np.maximum(BW.sum(1),1e-6)[:,None]; KEYS={k.name:(lambda c:(k.data.foreach_get('co',c),c.reshape(-1,3)-BV)[1])(np.empty(len(BV)*3)) for k in (me.shape_keys.key_blocks[1:] if me.shape_keys else ())}
isb=lambda names:np.array([any(b.startswith(n) for n in names) for b in bones]); ARM=isb(['uarm','farm','ftw','hand','th1','th2','th3','ix','md','rg','lt']); HND=isb(['hand','th1','th2','th3','ix','md','rg','lt']); wa=BW[:,ARM].sum(1); wh=BW[:,HND].sum(1); FA=np.array([wa[list(f)].mean() for f in BF]); FH=np.array([wh[list(f)].mean() for f in BF])
def mk(sel): f=[BF[i] for i in np.where(sel)[0]]; return BVHTree.FromPolygons([tuple(p) for p in BV],f),f
TT,TA=mk((FA<.45)),mk((FH<.2))
def near(X,T,Q):
    """X 每点落到身体最近的面上，按重心坐标取 Q（权重或位移）"""
    t,fs=T; O=np.empty((len(X),)+Q.shape[1:],'f')
    for i,x in enumerate(X):
        c,n,k,d=t.find_nearest(Vector(x)); f=list(fs[k]); w=1/(np.linalg.norm(BV[f]-np.array(c),axis=1)+1e-5)**2; w/=w.sum(); O[i]=np.tensordot(w,Q[f],1)
    return O
def lap(E,n,Q,it,hold=None):
    A,B=E.T; dg=np.maximum(np.bincount(A,minlength=n)+np.bincount(B,minlength=n),1); s=Q.shape; q=Q.reshape(n,-1).astype('f').copy(); use=np.where(np.abs(q).max(0)>1e-7)[0]
    for _ in range(it):
        for j in use: q[:,j]=.5*q[:,j]+.5*(np.bincount(A,q[B,j],n)+np.bincount(B,q[A,j],n))/dg
    return q.reshape(s)
def lim(W): 
    k=np.argsort(-W,1)[:,4:]; W=W.copy(); np.put_along_axis(W,k,0,1); W[W<.004]=0; return W/np.maximum(W.sum(1),1e-9)[:,None]
def nrm(P,F): N=np.zeros_like(P); c=np.cross(P[F[:,2]]-P[F[:,0]],P[F[:,3]]-P[F[:,1]]); [np.add.at(N,F[:,i],c) for i in range(4)]; return shade.unit(N)
def near_n(X,P,N):
    from mathutils.kdtree import KDTree
    k=KDTree(len(P)); [k.insert(p,i) for i,p in enumerate(P)]; k.balance(); return N[[k.find(x)[1] for x in X]]
def outward(P,F,c=(0,-.03)): n=nrm(P,F); return F if (n[:,0]*(P[:,0]-c[0])+n[:,1]*(P[:,1]-c[1])+.3*n[:,2]).sum()>0 else F[:,::-1]
OBJ=[]
COLL={n:bpy.data.collections.new(n) for n in('正式版','低面版')}; [bpy.context.scene.collection.children.link(c) for c in COLL.values()]
def add(name,parts,mats,keys=(),wear=None,sub=0,low=None,cols=None,puff=0):
    """parts：[(P,F,材质序号,W,粗细,SB,PN 或 None,{形变:位移}[,BK])]，合成一个对象。
    low 给了就出两份：名字_正式（全细）和 名字（减面）。low 每项对应一个 part：None 原样，面数组 换成稀的面，数字 原样但往外抬这么多（线和影片，免得陷进粗一点的布面）
    减面版的点是正式版的点里挑出来的，权重、形变、属性完全一样，不会对不上"""
    P=np.concatenate([p[0] for p in parts]); n0=np.r_[0,np.cumsum([len(p[0]) for p in parts])]; cat=lambda f:np.concatenate([np.broadcast_to(f(p),(len(p[0]),)) for p in parts])
    N=np.concatenate([nrm(p[0],p[1]) for p in parts]); th=cat(lambda p:p[4]); sb=cat(lambda p:p[5]); bk=cat(lambda p:p[8] if len(p)>8 and p[8] is not None else 1.); PN=np.concatenate([p[6] if p[6] is not None else nrm(p[0],p[1]) for p in parts]); W=np.concatenate([lim(p[3]) for p in parts]); ks=[k for k in keys if k in KEYS or k in('half','lean','rise','sit')]; DD={k:np.concatenate([p[7].get(k,np.zeros_like(p[0])) for p in parts]) for k in ks}
    def make(nm,F,mi,X,col,coll):
        u=np.unique(F); mp=np.full(len(P),-1); mp[u]=np.arange(len(u)); f=mp[F]; m=bpy.data.meshes.new(nm); m.from_pydata(X[u].tolist(),[],f.tolist()); m.update(); m.polygons.foreach_set('use_smooth',[True]*len(f)); m.polygons.foreach_set('material_index',mi.astype('i'))
        for k in mats: m.materials.append(bpy.data.materials.get(k) or bpy.data.materials.new(k))
        for a,ty,d in(('_ON','FLOAT_VECTOR',N*th[:,None]),('_PN','FLOAT_VECTOR',PN)): m.attributes.new(a,ty,'POINT').data.foreach_set('vector',d[u].astype('f').ravel())
        for a,d in(('_SB',sb),('_BK',bk)): m.attributes.new(a,'FLOAT','POINT').data.foreach_set('value',d[u].astype('f'))
        o=bpy.data.objects.new(nm,m); COLL[coll].objects.link(o)
        if low is None and not sub: COLL['低面版'].objects.link(o)
        w=W[u]
        for j in np.where(w.max(0)>0)[0]:
            g=o.vertex_groups.new(name=bones[j])
            for i in np.where(w[:,j]>0)[0]: g.add([int(i)],float(w[i,j]),'REPLACE')
        if ks:
            o.shape_key_add(name='基础')
            for k in ks: q=o.shape_key_add(name=k); q.data.foreach_set('co',(X[u]+DD[k][u]).astype('f').ravel()); q.value=0
        x=o.modifiers.new('骨架','ARMATURE'); x.object=ar; o.parent=ar; o['wear']=wear or name
        if col is not None: m.color_attributes.new('Col','FLOAT_COLOR','CORNER').data.foreach_set('color',np.concatenate([col,np.ones(col.shape[:2]+(1,))],-1).astype('f').ravel())
        OBJ.append((nm,len(f),len(ks),int((w>0).sum(1).max()))); return o
    FH=[p[1] for p in parts]; put=lambda FF,k:(np.concatenate([f+n for f,n in zip(FF,n0)]),np.repeat([p[2] for p in parts],[len(f) for f in FF]),None if cols is None else np.concatenate([np.broadcast_to(c[k] if c is not None else 1.,(len(f),4,3)) for c,f in zip(cols,FF)]))
    F,mi,c=put(FH,0)
    if sub: o=make(name,F,mi,P,c,'低面版'); return fine(o,name+'_正式')
    o=make(name+('_正式' if low is not None else ''),F,mi,P,c,'正式版')
    if low is not None:
        FL=[]; X=P.copy()
        if puff: X+=clear_(P,parts,low,n0)
        for k,(p,l) in enumerate(zip(parts,low)):
            if isinstance(l,float):
                SF_=[(np.asarray(q[1])+n,np.asarray(q[1] if z is None else z)+n) for q,z,n in zip(parts,low,n0) if not isinstance(z,float)]; th_,tl_=(BVHTree.FromPolygons(P.tolist(),np.concatenate([x[h] for x in SF_]).tolist()) for h in(0,1))      # 布面（全细、减面），线和影片贴着它
                for i in range(n0[k],n0[k+1]): c,_,_,_=th_.find_nearest(Vector(P[i])); e,m_,_,_=tl_.find_nearest(Vector(P[i])); v=P[i]-np.array(c); v=v if np.linalg.norm(v)>1e-5 else np.array(m_)*1e-4; X[i]=np.array(e)+v*(1+l/max(np.linalg.norm(v),1e-5))
                l=None
            FL.append(p[1] if l is None else l)
        F,mi,c=put(FL,1); make(name,F,mi,X,c,'低面版')
    return o
def clear_(P,parts,low,n0):
    """低面袜子：面大了会往里切，腿从布里顶出来的地方把布往外推，别处不动；线跟着最近的布点走。正式身体和低面身体都查"""
    T=[]
    for n in('身体_正式','身体'):
        o=bpy.data.objects.get(n)
        if o is not None: T.append(BVHTree.FromPolygons([v.co[:] for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons]))
    k=[i for i,p in enumerate(parts) if len(p[0])==max(len(q[0]) for q in parts)][0]; a,b=n0[k],n0[k+1]; f=np.asarray(low[k]); Q=np.array(P[a:b],float); u_=np.unique(f); D_=np.zeros(len(Q)); n_=nrm(Q,f); g=np.array([(x,y) for x in(0,.25,.5,.75,1) for y in(0,.25,.5,.75,1)]); w=np.stack([(1-g[:,0])*(1-g[:,1]),g[:,0]*(1-g[:,1]),g[:,0]*g[:,1],(1-g[:,0])*g[:,1]],1); need0=0; ztop=Q[u_,2].max()-.006; cen=Q[u_][Q[u_,2]>ztop-.02][:,:2].mean(0)
    for it in range(6):
        X=Q+n_*D_[:,None]; add=np.zeros(len(Q))
        for q in f:
            if Q[q,2].min()<.075 or Q[q,2].max()>ztop: continue                 # 鞋里面的、袜口翻边那圈不管
            S=w@X[q]; m=n_[q].mean(0); m/=np.linalg.norm(m); e=0.
            if m[:2]@(Q[q,:2].mean(0)-cen)<=0: continue
            for p in S:
                for t in T:
                    c,_,_,h=t.ray_cast(Vector(p+m*.008),Vector(-m),.016)
                    if c is not None: e=max(e,.0010-(h-.008))
            if e>1e-5: add[q]=np.maximum(add[q],e)
        need0=max(need0,add.max()); D_=np.minimum(D_+add,.004)
        if add.max()<2e-5: break
    print('  低面袜子最多往外让 %.1f mm，动了 %d 点'%(D_.max()*1e3,(D_>1e-4).sum())); O=np.zeros_like(P); O[a:b]=n_*D_[:,None]; V=Q[u_]
    for i,p in enumerate(parts):
        if i!=k:
            for j in range(n0[i],n0[i+1]): z=u_[np.argmin(((V-P[j])**2).sum(1))]; O[j]=n_[z]*D_[z]
    return O
def fine(lo,nm):
    """低面笼子细分一档，烘成单独的正式版（网页遇到成对的物体就不再自己细分）；形变逐个算，权重和点属性随细分插值"""
    ar.data.pose_position='REST'; x=lo.modifiers.new('细分','SUBSURF'); x.levels=1; x.boundary_smooth='PRESERVE_CORNERS'; lo.modifiers['骨架'].show_viewport=False; ks=lo.data.shape_keys.key_blocks if lo.data.shape_keys else []
    def ev():
        dg=bpy.context.evaluated_depsgraph_get(); dg.update(); return bpy.data.meshes.new_from_object(lo.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg)
    co=lambda m:(lambda q:(m.vertices.foreach_get('co',q),q.copy())[1])(np.zeros(len(m.vertices)*3,'f'))
    m=ev(); K={}
    for k in ks[1:]: k.value=1; q=ev(); K[k.name]=co(q); k.value=0; bpy.data.meshes.remove(q)
    m.name=nm; o=bpy.data.objects.new(nm,m); COLL['正式版'].objects.link(o)
    if not o.vertex_groups:
        for g in lo.vertex_groups: o.vertex_groups.new(name=g.name)
    W=np.zeros((len(m.vertices),len(o.vertex_groups)))
    for v in m.vertices:
        for g in v.groups: W[v.index,g.group]=g.weight
    z=np.sort(W,1)[:,-4][:,None] if W.shape[1]>4 else 0; W=np.where(W>=z,W,0); r_=np.argsort(-W,1)[:,4:]; np.put_along_axis(W,r_,0,1); W/=W.sum(1,keepdims=True)
    for j,g in enumerate(o.vertex_groups):
        g.remove(list(range(len(W))))
        for i in np.where(W[:,j]>0)[0]: g.add([int(i)],float(W[i,j]),'REPLACE')
    if K:
        o.shape_key_add(name='基础')
        for k,q in K.items(): s_=o.shape_key_add(name=k); s_.data.foreach_set('co',q); s_.value=0
    y=o.modifiers.new('骨架','ARMATURE'); y.object=ar; o.parent=ar; o['wear']=lo['wear']; lo.modifiers.remove(x); lo.modifiers['骨架'].show_viewport=True; ar.data.pose_position='POSE'
    OBJ.append((nm,len(m.polygons),len(K),int((W>0).sum(1).max()))); return o
def thin(G,P,F,rs=2,cs=1):
    """规则网格抽稀：G 是一片片的点号表 [行,列]，隔 rs 行、cs 列取一条；方向照原来的面"""
    o=[]; n=nrm(P,F)
    for g in G:
        q=g[::rs,::cs]; f=np.stack([q[:-1,:-1],q[:-1,1:],q[1:,1:],q[1:,:-1]],-1).reshape(-1,4); f=f[np.array([len(set(a))>2 for a in f.tolist()])]; x=np.cross(P[f[:,2]]-P[f[:,0]],P[f[:,3]]-P[f[:,1]]); s=(x*n[f].mean(1)).sum(); o.append(f if s>0 else f[:,::-1])
    return np.concatenate(o)
KU=[k for k in KEYS if k[:2] in('up','fw')]; KH=[k for k in KEYS if k[:3]=='hip']
def skin(P,F,T,it,keys): E=shade.edges(F); W=lap(E,len(P),near(P,T,BW),it); return W,{k:lap(E,len(P),near(P,T,KEYS[k]),it) for k in keys}
COR=json.load(open(os.environ.get('CORJ','G:/Firelily_game/model3d/body3/bind/correctives.json'),encoding='utf8'))['keys']; KID={b.name:[bi[c.name] for c in [b]+list(b.children_recursive)] for b in ar.data.bones}
def psd(P,F,W,D,keys,gap=.0045,cap_=.016,it=9,hold=None):
    """每个形变键的那个角度上摆一次，布陷进身体的地方推出来，换算回静止空间，记进这个键"""
    E=shade.edges(F); W=lim(W); rest=None; T0=BVHTree.FromPolygons(BV.tolist(),BF); 
    def sd(T,X,ix): 
        d=np.full(len(X),9.); n=np.zeros((len(X),3))
        for i in ix:
            c,nn,_,r=T.find_nearest(Vector(X[i]),.06)
            if c is not None: v=Vector(X[i])-c; s=1 if v.dot(nn)>0 else -1; d[i]=s*r; n[i]=np.array(nn if r<1e-5 else v*(s/r))
        return d,n
    d0,_=sd(T0,P,range(len(P))); tot=0
    for k in keys:
        if k not in COR or k not in KEYS: continue
        c=COR[k]; w_=c['axis']; ax=np.array((w_[0],-w_[2],w_[1])); ax/=np.linalg.norm(ax); an=float(np.array(c['curve'])[np.argmax(np.array(c['curve'])[:,1]),0]); R3=np.array(Matrix.Rotation(math.radians(an),3,Vector(ax))); h=np.array(ar.data.bones[c['bone']].head_local); ks=KID[c['bone']]; wb=BW[:,ks].sum(1)[:,None]; wc=W[:,ks].sum(1); ix=np.where(wc>.004)[0]
        rt=lambda X,w:X*(1-w)+((X-h)@R3.T+h)*w
        B=rt(BV+KEYS[k],wb); T=BVHTree.FromPolygons(B.tolist(),BF); X0=rt(P+D.get(k,0*P),wc[:,None]); X=X0.copy(); g=np.minimum(np.maximum(d0,.001),gap)
        for _ in range(it):
            d,n=sd(T,X,ix); m=np.maximum(g-d,0); m[d<-.03]=0; X+=n*(m*.7)[:,None]; dl=X-X0; dl=lap(E,len(P),dl,1); X=X0+dl
        dl=X-X0; l=np.linalg.norm(dl,axis=1); dl*=np.minimum(1,cap_/np.maximum(l,1e-9))[:,None]; A=np.eye(3)[None]*(1-wc)[:,None,None]+R3[None]*wc[:,None,None]; D[k]=D.get(k,0*P)+np.linalg.solve(A,dl[...,None])[...,0]; tot=max(tot,l.max())
    # 抬腿类再按两腿一起抬摆一遍（坐、蹲）：臀底和裆是两边合起来顶出来的，推的量按左右分给两个键
    for k in [k for k in keys if k[:3]=='hip' and k[-1]=='L' and k[:-1]+'R' in KEYS and k in COR]:
        k2=k[:-1]+'R'; Bp=BV+KEYS[k]+KEYS[k2]; X0=P+D[k]+D[k2]; A=np.zeros((len(P),3,3)); tB=np.zeros_like(BV); tX=np.zeros_like(P); s_=0
        for kk in(k,k2):
            c=COR[kk]; w_=c['axis']; ax=np.array((w_[0],-w_[2],w_[1])); ax/=np.linalg.norm(ax); an=float(np.array(c['curve'])[np.argmax(np.array(c['curve'])[:,1]),0]); R3=np.array(Matrix.Rotation(math.radians(an),3,Vector(ax))); h=np.array(ar.data.bones[c['bone']].head_local); ks=KID[c['bone']]; wb=BW[:,ks].sum(1)[:,None]; wc=W[:,ks].sum(1)[:,None]
            tB+=((Bp-h)@R3.T+h-Bp)*wb; tX+=((X0-h)@R3.T+h-X0)*wc; A+=(R3-np.eye(3))[None]*wc[...,None]
        B=Bp+tB; T=BVHTree.FromPolygons(B.tolist(),BF); X0=X0+tX; X=X0.copy(); A+=np.eye(3)[None]; g=np.minimum(np.maximum(d0,.001),gap); ix=np.where(P[:,2]<1.0)[0]
        for _ in range(it): d,n=sd(T,X,ix); m=np.maximum(g-d,0); m[d<-.03]=0; X+=n*(m*.7)[:,None]; X=X0+lap(E,len(P),X-X0,1)
        dl=X-X0; l=np.linalg.norm(dl,axis=1); dl*=np.minimum(1,cap_/np.maximum(l,1e-9))[:,None]; dr=np.linalg.solve(A,dl[...,None])[...,0]; sL=np.clip(.5+P[:,0]/.05,0,1)[:,None]; D[k]=D[k]+dr*sL; D[k2]=D[k2]+dr*(1-sL)
    print('  形变补推最多 %.1f mm'%(tot*1e3)); return D
FS=BW[:,isb(['uarm','farm','ftw'])].sum(1); TL,TR=[mk(np.array([FS[list(f)].mean()>.55 and BV[list(f),0].mean()*g>0 for f in BF])&(FH<.2)) for g in(1,-1)]
def topskin(P,E,reg,al,keys):
    """上衣类：衣身抄躯干；袖子从袖窿往袖口渐渐只抄胳膊（袖底离胳膊远，按最近点会错抄到躯干上，抬手时就拖着不走）"""
    s=np.abs(reg)>.5; u=np.clip((al-.04)/.42,0,1); u=(u*u*(3-2*u))[:,None]
    def mix(Q):
        t=near(P,TT,Q); a=near(P,TA,Q); arm=np.where((reg>0).reshape((-1,)+(1,)*(Q.ndim-1)),near(P,TL,Q),near(P,TR,Q)); return np.where(s[:,None],a*(1-u)+arm*u,t)
    n=len(P); near_=np.clip(1-al/.5,0,1)*s; hold=(np.clip((al-.35)/.3,0,1)*s)[:,None]
    def go(Q): q=mix(Q); q1=lap(E,n,q,30); q0=lap(E,n,q,8); return q1*(1-hold)+q0*hold
    return go(BW),{k:go(KEYS[k]) for k in keys}
# ---- 坐姿（网页真实的坐下过程里取两个时刻）
Q=__import__('mathutils').Quaternion; exec(open(R+'tools/webpose.py',encoding='utf8').read()); WP=json.load(open(R+'tmp/webpose.json')); SITF=dict(half=11,lean=16,rise=21,sit=27); SM={}
for kind in('skirt','shorts'):
    for nm,i in SITF.items(): v_=pose_web(ar,WP[kind]['F'][i],COR); SM[kind,nm]=(np.array([np.array(ar.pose.bones[b].matrix@ar.data.bones[b].matrix_local.inverted()) for b in bones]),v_,WP[kind]['seat'][1][1])
for b_ in ar.pose.bones: b_.matrix_basis=Matrix()
bpy.context.view_layer.update()
def lbsm(X,W,Ms): return np.einsum('vb,bij->vij',lim(W),Ms)
def straight(P,G,z1):
    """后片下段拉直：从 z1 往下照直垂，不往里勾；靠侧缝渐渐放手"""
    P=P.copy(); nc=G.shape[1]; k=np.clip(np.minimum(np.arange(nc),np.arange(nc)[::-1])/5,0,1); k=k*k*(3-2*k)
    for j in range(nc):
        g=G[:,j]; r=np.where(P[g,2]>=z1)[0]; r=r[0] if len(r) else len(g)-1; r=min(r,len(g)-4); t=(P[g[r:r+4]]-P[g[r]])[1:].mean(0); q=P[g[:r+1]].copy(); q[:,:2]=P[g[r],:2]; q[:,1]+=.002*(1-np.arange(r+1)/max(r,1)); P[g[:r+1]]=P[g[:r+1]]*(1-k[j])+q*k[j]
    return P
def calm(P,G,it):
    """后片顺着竖向抹平前后起伏，侧面看背线是一条顺弧"""
    P=P.copy(); nc=G.shape[1]; k=np.clip(np.minimum(np.arange(nc),np.arange(nc)[::-1])/6,0,1); Y=P[G][...,1].copy(); Y0=Y.copy()
    for _ in range(it): Y[1:-1]=.5*Y[1:-1]+.25*(Y[2:]+Y[:-2]); Y[0]=.5*Y[0]+.5*(2*Y[1]-Y[2])
    for _ in range(6): Y[:,1:-1]=.5*Y[:,1:-1]+.25*(Y[:,2:]+Y[:,:-2])
    P[G,1]=Y0*(1-k)+Y*k; return P
LW=.0015                                                  # 画线宽（米）
def body_ribbons(L): return ln.merge([ln.ribbon(*a[:3],**(a[3] if len(a)>3 else {})) for a in L])
def under(P,F,pn,lines,tag,base,half):
    """松褶下面压一笔浅影，线跟着布上真正凹下去的地方"""
    E_=shade.edges(F); o_=mesh('u',P,F); C_=shade.Cast(tree(o_)); bpy.data.objects.remove(o_); dp=((shade.smooth(P,E_,30)-shade.smooth(P,E_,2))*pn).sum(1)*1000; o=[]
    for fr_,ls in((True,lines[0]),(False,lines[1])):
        m=(pn[:,1]<0) if fr_ else (pn[:,1]>0)
        for i,(g,w,h) in enumerate(ls):
            vt=tag=='裤' and i%2==1
            if vt and not fr_: continue
            g=np.array(g,float); g[:,0]=np.clip(g[:,0],-half,half); g[:,1]-=0 if vt else w*1.6; g[:,1]=np.maximum(g[:,1],P[:,2].min()+.030) if vt else g[:,1]; g=np.array(st.resample(g,8)); c=shade.valley((P[m,0],P[m,2],dp[m]),g,.013); c=c if c[0,0]<c[-1,0] else c[::-1]; o.append(shade.stroke(c,.0024 if vt else min(base*h/.0055,.0042),C_,fr_))
    return o
def sit_body(kind,nm):
    Ms,v_,sz=SM[kind,nm]; A=lbsm(BV,BW,Ms); X=BV+sum(KEYS[k]*x for k,x in v_.items() if x>1e-4 and k in KEYS); return np.einsum('vij,vj->vi',A[:,:3,:3],X)+A[:,:3,3],sz
def sitwear(P,F,W,D,kind,loose,hold):
    """裤子坐下：骨头摆好以后，裤筒离腿太远的往腿上收，凳面以下的压平铺在凳面上，抹顺。返回 {形变: 位移}。hold 1 的地方不动（腰）"""
    E=shade.edges(F); o={}; bd=np.zeros(len(P),bool); e_=np.sort(np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,3]],F[:,[3,0]]],1); ue,c_=np.unique(e_,axis=0,return_counts=True); bd[ue[c_==1]]=True; be=ue[c_==1]
    for nm in SITF:
        Ms,v_,sz=SM[kind,nm]; A=lbsm(P,W,Ms); X0=P+sum(D[k]*x for k,x in v_.items() if x>1e-4 and k in D); Y0=np.einsum('vij,vj->vi',A[:,:3,:3],X0)+A[:,:3,3]; B,_=sit_body(kind,nm); T=BVHTree.FromPolygons(B.tolist(),TT[1]); Y=Y0.copy(); fr=(1-hold)[:,None]
        for it in range(6):
            for i in np.where(hold<.99)[0]:
                c,n,_,d=T.find_nearest(Vector(Y[i]))
                v=Vector(Y[i])-c; s=d if v.dot(n)>0 else -d; g=max(s,loose[0]) if s<loose[0] else loose[0]+(s-loose[0])*(loose[1] if it==0 else 1.)
                if abs(g-s)>1e-6: Y[i]+=np.array(n if s<1e-5 else v/d)*(g-s)*fr[i]
            Y[:,2]=np.maximum(Y[:,2],sz+.0015)
            dl=lap(E,len(P),Y,2); Y=np.where((~bd)[:,None],Y*(1-.6*fr)+dl*.6*fr,Y); q=np.zeros_like(Y); k_=np.bincount(be.ravel(),minlength=len(P)); [np.add.at(q,be[:,a],Y[be[:,1-a]]) for a in(0,1)]; Y[bd]=.5*Y[bd]+.5*(q[bd]/k_[bd][:,None])*fr[bd]+.5*Y[bd]*(1-fr[bd])
        Y[:,2]=np.maximum(Y[:,2],sz+.0012); o[nm]=np.einsum('vij,vj->vi',np.linalg.inv(A[:,:3,:3]),Y-Y0)
    return o
def vnear(X,P,N): return near_n(X,P,N)
def slim(P,reg,al,cuff):
    """袖子往（改细后的）胳膊收：袖窿处不动，到袖口收到 cuff 倍"""
    P=P.copy()
    for g,s in((1,'L'),(-1,'R')):
        a=np.array(ar.data.bones['uarm'+s].head_local); d=np.array(ar.data.bones['uarm'+s].tail_local)-a; d/=np.linalg.norm(d); k=np.where(reg*g>.5)[0]; v=P[k]-a; l=v@d; p=v-l[:,None]*d; t=np.clip((al[k]-.15)/.85,0,1); t=t*t*(3-2*t); P[k]=a+l[:,None]*d+p*(1-(1-cuff)*t)[:,None]
    return P
def pit(P,F,M):
    """腋下的碎描边关掉：袖子朝身体那半圈、衣身上离腋下点近的一片。返回描边粗细倍数"""
    reg,al=M['reg'],M['al']; n=nrm(P,F); on=np.ones(len(P))
    for g,s in((1,'L'),(-1,'R')):
        a=np.array(ar.data.bones['uarm'+s].head_local); d=np.array(ar.data.bones['uarm'+s].tail_local)-a; d/=np.linalg.norm(d); out=np.array((g,0,0.))-d*(g*d[0]); out/=np.linalg.norm(out); side=n@out; on[(reg*g>.5)&(side<np.where(al<.8,.55,.05))]=0
        sl=np.concatenate([M['g_S'+q+s][:,0] for q in 'FB']); c=P[sl[np.argsort(P[sl,2])[:4]]].mean(0); r_=np.linalg.norm(P-c,axis=1); on*=np.where(np.abs(reg)<.5,np.clip((r_-.026)/.010,0,1),1.)
    return on
# ---- 上衣
M=L('shirt_m'); P=slim(straight(calm(M['P'],M['g_B'],30),M['g_B'],1.035),M['reg'],M['al'],.935); F=outward(P,M['F']); reg=M['reg']; E=shade.edges(F); W,D=topskin(P,E,reg,M['al'],KU)
D=psd(P,F,W,D,KU); PN=shade.shirt_pn(P,F,reg,M['al'],M['A0'],M['AD']); SHT=BVHTree.FromPolygons(P.tolist(),F.tolist())
def onshirt(X):
    """贴在上衣上的东西（影片、领子、胸挡）：直接抄上衣的权重和形变，一起动"""
    Wo=np.zeros((len(X),NB),'f'); Do={k:np.zeros((len(X),3)) for k in D}
    for i,x in enumerate(X): c,n,k,d=SHT.find_nearest(Vector(x)); f=F[k]; w=1/(np.linalg.norm(P[f]-np.array(c),axis=1)+1e-5)**2; w/=w.sum(); Wo[i]=w@W[f]; [Do[q].__setitem__(i,w@D[q][f]) for q in D]
    return Wo,Do
TS=tree(mesh('t',P,F)); BWS=bow.build(lambda x,z:(lambda y:y if y is not None else -.12)(frontsurf(TS)(x,z))); C=L('collar'); CP=C['P']; CF=outward(CP,C['F'])
dp=((shade.smooth(P,E,34)-shade.smooth(P,E,3))*PN).sum(1)*1000; nv,nu=11,17; gw={'翼'+k:BWS['翼'+k][0][:nv*nu].reshape(nv,nu,3) for k in 'LR'}; gt={'飘带'+k:BWS['飘带'+k][0].reshape(17,13,3) for k in 'LR'}
dec=shade.decals(P,F,reg,TS,None,CP[C['I'][:,-1]],{**gw,**gt},dp); bpy.data.objects.remove(bpy.data.objects['t'])
VT=CP[C['I'][0,-1]]; tipw=lambda X,lo=.20:np.clip((np.linalg.norm(X-VT,axis=1)-.004)/.030,lo,1)      # V 尖：各层的描边在这里收细，只留领边两笔
parts=[(P,F,0,W,np.where(np.linalg.norm(P-VT,axis=1)<.035,0.,1.)*pit(P,F,M),.5,PN,D)]; K=L('collar_dk'); w,d=onshirt(K['P']); parts.append((K['P'],outward(K['P'],K['F']),0,w,np.clip((K['P'][:,2]-VT[2]-.030)/.02,0,1),.5,None,d))
for n,(p,f) in dec.items(): w,d=onshirt(p); parts.append((p,f,0,w,0.,0.,None,d))
GR=lambda M:[M[k] for k in('g_F','g_B','g_SFL','g_SBL','g_SFR','g_SBR')]
add('上衣',parts,['shirt'],KU,wear='sailor_top',low=[thin(GR(M),P,F),None]+[.0002]*(len(parts)-2))
# ---- 水手领（蓝线距离存 edge）
w,d=onshirt(CP); w=lap(shade.edges(CF),len(CP),w,6); CN=nrm(CP,CF); FT={n:np.array([x['blender']['head'] for x in CJ['chains']['flap_'+n]['nodes']]+[CJ['chains']['flap_'+n]['nodes'][-1]['blender']['tail']]) for n in 'RCL'}
def flap(P,w):
    """领后片：肩线后面往下渐渐交给左中右三条链；正面和肩上仍跟衣身"""
    x0=[FT[n][0][0] for n in 'RCL']; zt=np.mean([FT[n][0][2] for n in 'RCL']); zb=FT['C'][-1][2]; g=np.clip((zt-P[:,2])/(zt-zb),0,1)*np.clip((P[:,1]-.030)/.02,0,1); g=g*g*(3-2*g)*.85; sg=ch.blendseg(np.clip((zt-P[:,2])/(zt-zb),0,1),(0,.5,1)); W=np.zeros_like(w); u=np.clip(np.interp(P[:,0],x0,[0,1,2]),0,2)
    for k,n in enumerate('RCL'): f=np.clip(1-np.abs(u-k),0,1); [W.__setitem__((slice(None),bi[f'flap_{n}_{j+1}']),f*sg[:,j]) for j in(0,1)]
    return w*(1-g)[:,None]+W*g[:,None]
w=flap(CP,w); parts=[(CP,CF,0,w,tipw(CP),.5,shade.unit(shade.smooth(CN,shade.edges(CF),20)),d)]
ED=np.load(R+f'tmp/{pre}_collar_edge.npy').reshape(C['I'].shape); G_=CP[C['I']]; NG=CN[C['I']]; ST=[]
for i_ in range(len(G_)):                                  # 每一行上找离外缘 8 和 14.2 毫米的位置
    e_=ED[i_][::-1]; e_=np.maximum.accumulate(e_); q=[]
    for v_ in(14.2,12.1,10.1,8.0): t_=np.interp(v_,e_,np.arange(len(e_))) if e_[-1]>v_ else len(e_)-1; a_=int(min(t_,len(e_)-2)); f_=t_-a_; g_=G_[i_][::-1]; n_=NG[i_][::-1]; q.append((g_[a_]*(1-f_)+g_[a_+1]*f_)+(n_[a_]*(1-f_)+n_[a_+1]*f_)*.0006)
    ST.append(q)
ST=np.array(ST); m_,k_=ST.shape[:2]; I_=np.arange(m_*k_).reshape(m_,k_); SF_=np.stack([I_[:-1,:-1],I_[:-1,1:],I_[1:,1:],I_[1:,:-1]],-1).reshape(-1,4); SP_=ST.reshape(-1,3); SF_=SF_ if (nrm(SP_,SF_)*near_n(SP_,CP,CN)).sum()>0 else SF_[:,::-1]; ws,ds=onshirt(SP_); ws=flap(SP_,ws)
add('水手领',parts+[(SP_,SF_,1,ws,0.,.5,near_n(SP_,CP,parts[0][6]),ds)],['collar','bow'],KU,wear='sailor_top',sub=1)
# ---- 蝴蝶结：结和翼跟 bowK，飘带往下渐渐交给 bow（以后换成实时布料的结果）
parts=[]; one=lambda n:np.eye(NB,dtype='f')[bi[n]]
for n,(p,f) in BWS.items():
    w=np.repeat(one('bowK')[None],len(p),0)
    if '带' in n and '飘' in n:
        t=np.clip((p[:,2].max()-p[:,2])/np.ptp(p[:,2]),0,1); sg=ch.blendseg(t,(0,.31,.62,1)); w=np.zeros((len(p),NB),'f'); [w.__setitem__((slice(None),bi[f'tie_{n[-1]}_{k+1}']),sg[:,k]) for k in range(3)]
    if '领下' in n: w=onshirt(p)[0]
    parts.append((p,np.array(f),0,w,0. if '翼里' in n else .9,.5-(.25 if ('翼里' in n or '领下' in n) else 0),None,{}))
add('蝴蝶结',parts,['bow'],wear='sailor_top',sub=1)
# ---- 裙子套装：裙片 + 腰头 + 安全裤，一个对象
S=L('skirt_m'); SP=S['P']; SF=outward(SP,S['F']); n=len(SP)//(sk.NR+1); names,sw=ch.skirt_weights(SP); w=np.zeros((len(SP),NB),'f'); w[:,[bi[k] for k in names]]=sw
BP,BFc=sk.band(); BFc=outward(BP,BFc); wb=np.zeros((len(BP),NB),'f'); wb[:,bi['hips']]=1; Q=L('safety_m'); QF=outward(Q['P'],Q['F']); qw,qd=skin(Q['P'],QF,TT,8,KH); qd=psd(Q['P'],QF,qw,qd,KH,gap=.0022)
# 裙褶线：每个褶的外折边从腰到摆一整条；裙片自己的描边往后推，只留外轮廓和摆边
u_,d_,t_=sit.pleat_uv(); I_=np.arange(len(SP)).reshape(-1,n); SN=nrm(SP,SF); LP=[];LU=[]; c_=np.array(sk._H['c'],float)
for i in range(sk.N):
    j=i*sum(sk.SEG)+sk.SEG[0]; C0=SP[I_[:,j]]; rad=ln.unit(np.c_[C0[:,:2]-c_,np.zeros(len(C0))]); s_=np.linspace(.012,1,48); tt_=np.arange(len(C0))/(len(C0)-1); C1=np.stack([np.interp(s_,tt_,C0[:,k]) for k in range(3)],1); N1=ln.unit(np.stack([np.interp(s_,tt_,rad[:,k]) for k in range(3)],1)); C1[1:-1]=.25*C1[:-2]+.5*C1[1:-1]+.25*C1[2:]
    p,f,nn=ln.ribbon(C1,N1,.0017,taper=.10,lift=.0009,n=47); LP.append((p,f,nn)); uj=u_[I_[0,j]]; LU.append((s_,np.interp(s_,tt_,u_[I_[:,j]])))
RP,RF,RN=ln.merge(LP); tr=np.concatenate([np.r_[a,a] for a,_ in LU]); ur=np.concatenate([np.r_[b,b] for _,b in LU]); S3=ch.blendseg(tr,ch.SEG); cc_=np.array(fit._h['c'],float); q_=(ch.ang(RP,cc_)/(2*np.pi/ch.NS))%ch.NS; k_=np.floor(q_).astype(int)%ch.NS; f_=q_-np.floor(q_); f_=f_*f_*(3-2*f_); wr=np.zeros((len(RP),NB),'f'); rr_=np.arange(len(RP))
for j in range(3):
    np.add.at(wr,(rr_,np.array([bi[f'sk_{a:02d}_{j+1}'] for a in k_])),S3[:,j]*(1-f_)); np.add.at(wr,(rr_,np.array([bi[f'sk_{(a+1)%ch.NS:02d}_{j+1}'] for a in k_])),S3[:,j]*f_)
ks={}; kr={}; kq=sitwear(Q['P'],QF,qw,qd,'skirt',(.0018,.6),np.clip((Q['P'][:,2]-.86)/.05,0,1))
for nm in SITF:
    B_,_=sit_body('skirt',nm); T_=BVHTree.FromPolygons(B_.tolist(),TT[1]); Y,yn=sit.place(nm,u_,d_,t_,T_); ks[nm]=sit.torest(nm,Y)-SP; ks[nm][t_<1e-6]=0
    side=np.concatenate([np.r_[-np.ones(48),np.ones(48)] for _ in range(sk.N)]); Yr,rn=sit.place(nm,ur,np.zeros(len(ur))-.0010,tr,T_); _,tg_=sit.normals(sit.grid()[nm],ur,tr); hw=np.linalg.norm(RP.reshape(sk.N,2,48,3)[:,1]-RP.reshape(sk.N,2,48,3)[:,0],axis=-1)/2; hw=np.stack([hw,hw],1).ravel(); sg=np.sign(((RP-np.concatenate([np.r_[a,a] for a in RP.reshape(sk.N,2,48,3).mean(1)]))*np.cross(np.array((0,0,1.)),RN)).sum(1)+1e-12); Yr=Yr+tg_*(hw*sg)[:,None]*np.sign((tg_*(np.cross(np.array((0,0,1.)),RN)@sit.grid()['H_'+nm][:3,:3].T)).sum(1)+1e-12)[:,None]; kr[nm]=sit.torest(nm,Yr)-RP
add('裙子套装',[(SP,SF,0,w,1.,.5-sk.valley()/1.6,None,ks,np.where(t_>.97,1.,5.)),(BP,BFc,0,wb,1.,0.,None,{}),(Q['P'],QF,1,qw,1.,.5,None,{**qd,**kq}),(RP,RF,2,wr,0.,.5,None,kr)],['skirt','shorts','mline'],KH+['half','lean','rise','sit'],wear='skirt_set',low=[thin([np.c_[I_,I_[:,:1]]],SP,SF,2,2),None,thin([Q[k] for k in('g_FL','g_FR','g_BL','g_BR')],Q['P'],QF,2,2),.0002])
def segs(c,n,ok,cl,**kw):
    """一圈线只留 ok 的那几段，断口收尖"""
    if ok.all(): return [(c,n,LW,dict(closed=cl))]
    if cl: k=np.where(~ok)[0][0]; c,n,ok=(np.roll(x,-k,0) for x in(c,n,ok))
    o=[]; i=0
    while i<len(ok):
        j=i
        while j<len(ok) and ok[j]: j+=1
        if j-i>6: o.append((c[i:j],n[i:j],LW,dict(taper=.03)))
        i=j+1
    return o
# ---- 白短袖、白短裤
M=L('tee_m'); P=slim(calm(M['P'],M['g_B'],90),M['reg'],M['al'],.935); F=outward(P,M['F']); reg=M['reg']; E=shade.edges(F); W,D=topskin(P,E,reg,M['al'],KU+KH); D=psd(P,F,W,D,KU)
SHT=BVHTree.FromPolygons(P.tolist(),F.tolist()); q=L('tee_rib'); w,d=onshirt(q['P']); qn=q['P']-np.array((0,float(q['P'][:,1].mean()),0)); qn[:,2]=.025
TPN=shade.soften(shade.shirt_pn(P,F,reg,M['al'],M['A0'],M['AD']),P,F,.30); FN=nrm(P,F); nr_=lambda X:near_n(X,P,FN); RI=[]
for pick,v_ in((lambda m:np.abs(m[:,0])>.13,.010),(lambda m:m[:,2]<.90,.012)):
    for c_,cl_ in ln.iso(P,F,ln.boundary_dist(P,F,pick),v_):
        n_=nr_(c_); g_=np.sign(c_[:,0].mean()); s_='L' if g_>0 else 'R'; d_=np.array(ar.data.bones['uarm'+s_].tail_local)-np.array(ar.data.bones['uarm'+s_].head_local); d_/=np.linalg.norm(d_); u_=np.array((g_,0,0.))-d_*(g_*d_[0]); u_/=np.linalg.norm(u_)
        RI+=segs(c_,n_,(n_@u_>-.30) if v_==.010 else np.ones(len(c_),bool),cl_)      # 袖口线：贴着身体的内侧那段不画，背手时会从后背戳出来
son=pit(P,F,M); nr0=len(q['P'])//7; rb=q['P'].reshape(7,-1,3); RI.append((rb[1],qn.reshape(7,-1,3)[1],LW,dict(closed=True,lift=.0008))); lp,lf,lnn=body_ribbons(RI); lw,ld=onshirt(lp); FD=[(p_,f_) for p_,f_ in under(P,F,TPN,json.loads(str(M['fold'])),'衣',.0030,.093)]; FW=[onshirt(p_) for p_,_ in FD]
add('白短袖',[(P,F,0,W,son,.5,TPN,D),*[(p_,f_,0,w_,0.,0.,None,d_) for (p_,f_),(w_,d_) in zip(FD,FW)],(lp,lf,1,lw,0.,.5,None,ld),(q['P'],outward(q['P'],q['F']),0,w,1.,.5,shade.unit(qn),d)],['basetop','mline'],KU+KH,wear='basetop',low=[thin(GR(M),P,F)]+[.0002]*(len(FD)+1)+[None])
def crotch(P,F,k):
    """裤脚内侧抚平：边上的点只跟边上的邻居平均，不会往上缩；k 是每点抚平的力度"""
    E=np.concatenate([F[:,[i,(i+1)%4]] for i in range(4)]); E=E[E[:,0]!=E[:,1]]; S=np.sort(E,1); u,c=np.unique(S,axis=0,return_counts=True); b=np.zeros(len(P),bool); be=u[c==1]; b[be]=True; e=np.concatenate([u[~b[u[:,0]]|~b[u[:,1]]],be]); I=np.r_[e[:,0],e[:,1]]; J=np.r_[e[:,1],e[:,0]]; m=~b[I]|b[J]; I,J=I[m],J[m]; dg=np.maximum(np.bincount(I,minlength=len(P)),1)[:,None]
    def go(X,it):
        X=np.array(X,float)
        for _ in range(it): Y=np.zeros_like(X); np.add.at(Y,I,X[J]); X+=(Y/dg-X)*(k*.5)[:,None]
        return X
    return go
q=L('shorts_m'); P=q['P'].copy(); F=outward(P,q['F']); hz_=P[:,2].min(); inn=np.clip((.050-np.abs(P[:,0]))/.020,0,1)*np.clip(1-(P[:,2]-hz_-.03)/.05,0,1); flat_=crotch(P,F,inn); P=flat_(P,14); W,D=skin(P,F,TT,10,KH); D=psd(P,F,W,D,KH,gap=.0062,cap_=.024,it=14); W=flat_(W,40); W/=W.sum(1,keepdims=True); D={k:flat_(v,40) for k,v in D.items()}; r_=L('shorts_band'); wb,db=skin(r_['P'],r_['F'],TT,6,KH); PNs=shade.soften(shade.shorts_pn(P,F,float(q['zc']),float(q['yc']),q['leg']),P,F,.45*np.clip(np.maximum(np.abs(P[:,0])/.045,(P[:,2]-float(q['zc'])-.02)/.04),0,1))
SHT=BVHTree.FromPolygons(P.tolist(),F.tolist()); FN=nrm(P,F); hold=np.clip((P[:,2]-.88)/.04,0,1); sk_=sitwear(P,F,W,D,'shorts',(.0065,.30),hold); D={**D,**sk_}; zc=float(q['zc'])
def onshort(X):
    Wo=np.zeros((len(X),NB),'f'); Do={k:np.zeros((len(X),3)) for k in D}
    for i,x in enumerate(X): c,n,k,d=SHT.find_nearest(Vector(x)); f=F[k]; w=1/(np.linalg.norm(P[f]-np.array(c),axis=1)+1e-5)**2; w/=w.sum(); Wo[i]=w@W[f]; [Do[a].__setitem__(i,w@D[a][f]) for a in D]
    return Wo,Do
def hemgap():
    """裤脚靠中间那一小段（那里不描边）补一笔，前后各一段，只取朝前、朝后的部分，内侧不画"""
    o=[]
    for c_,cl_ in ln.iso(P,F,ln.boundary_dist(P,F,lambda m:m[:,2]<.66),.0010):
        n_=near_n(c_,P,FN); ok=(np.abs(c_[:,0])<.026)&(np.abs(n_[:,1])>.80)
        for sg in(-1,1):
            i_=np.where(ok&(n_[:,1]*sg>0))[0]
            if len(i_)<3: continue
            i_=i_[np.argsort(np.abs(c_[i_,0]))]; o.append((c_[i_],n_[i_],LW,dict(taper=.02,n=10)))
    return o
def outer(c,cl):
    """裤脚那圈线：朝内侧、看着会叠成一团的那段不画，两头收尖"""
    n=near_n(c,P,FN); return segs(c,n,~((np.abs(c[:,0])<.034)&(np.abs(n[:,1])<.22)),cl)
RI=[z for c_,cl_ in ln.iso(P,F,ln.boundary_dist(P,F,lambda m:m[:,2]<.66),.012) for z in outer(c_,cl_)]+hemgap(); o_=mesh('u',P,F); C_=shade.Cast(tree(o_)); bpy.data.objects.remove(o_)
for fr_ in(True,False):                                    # 两条裤腿的分界：从裆到裤脚一条线，跟着左腿内沿
    zz=np.linspace(zc-.002,zc-.050,24); c_=[C_.at(.0050+.0012*(zc-z_)/.09,z_,fr_) for z_ in zz]; c_=np.array([x for x in c_ if x is not None and len(x)==3]); RI.append((c_,np.tile((0,-1. if fr_ else 1.,0),(len(c_),1)),LW,dict(taper=.25,lift=.0022)))
bp=r_['P'].reshape(-1,96,3); RI.append((bp[1],ln.unit(bp[1]-bp[1].mean(0)),LW,dict(closed=True,lift=.0010))); lp,lf,lnn=body_ribbons(RI); lw,ld=onshort(lp)
FD=under(P,F,PNs,st.fold_lines(st.auto()),'裤',.0028,.105); FW=[onshort(p_) for p_,_ in FD]; on=np.where((np.abs(P[:,0])<.020)&(P[:,2]<zc+.05)&(P[:,2]>zc-.035),0.,1.)      # 裆底不描边，免得正面冒出一截短线
o=add('白短裤',[(P,F,0,W,on,.5,PNs,D),(r_['P'],outward(r_['P'],r_['F']),0,wb,1.,.5,None,db),*[(p_,f_,0,w_,0.,0.,None,d_) for (p_,f_),(w_,d_) in zip(FD,FW)],(lp,lf,1,lw,0.,.5,None,ld)],['baseshorts','mline'],KH+['half','lean','rise','sit'],wear='baseshorts',low=[thin([q[k] for k in('g_FL','g_FR','g_BL','g_BR')],P,F,2,1),None]+[.0002]*(len(FD)+1),cols=[(np.array((.968,.957,.942)),)*2]*(len(FD)+3))
# ---- 鞋袜
if os.path.exists(feet_file(pre)):
    Z=np.load(feet_file(pre),allow_pickle=True); yb=None
    for sx,sd in((1,'L'),(-1,'R')):
        for grp,nms in(('短袜',[x for x in Z['names'] if '袜' in x]),('皮鞋',[x for x in Z['names'] if '袜' not in x])):
            parts=[]
            for nmx in nms:
                p=Z[nmx+'_P']*(sx,1,1); f=Z[nmx+'_F']; f=f if sx>0 else f[:,::-1]
                if grp=='短袜': w,_=skin(p,f,TT,6,()); w[:, [bi[b] for b in bones if b.startswith('toe')]]=0
                else: 
                    j=np.array(ar.data.bones['toe'+sd].head_local); k=np.clip((j[1]-p[:,1]+.012)/.024,0,1)[:,None] if nmx!='扣' else np.zeros((len(p),1)); w=(1-k)*one('foot'+sd)+k*one('toe'+sd)
                parts.append((p,f,{'mline':1,'buckle':2}.get(dict(zip(Z['names'],Z['mats'])).get(nmx),0),w,0. if nmx.startswith('线') else 1.,.5,None,{}))
            get=lambda x,k:Z[x+k] if x+k in Z.files else None; fl=[(lambda a:None if a is None else (a if sx>0 else a[:,::-1]))(get(x,'_FL')) for x in nms]; cl=[(lambda a,b_:None if a is None else (a[:,::sx],b_[:,::sx]))(get(x,'_C'),get(x,'_CL')) for x in nms]; add(grp+sd,parts,['sock','mline'] if grp=='短袜' else ['shoe','mline','buckle'],wear='footwear',low=fl,cols=cl,puff=grp=='短袜')
# 穿脱清单 outfit.json 手工维护，抬高由 shoes2npz.py 写，这里不动它
for o_ in OBJ: print('对象 %s 面 %d 形变 %d 最多骨 %d'%o_)
for o in list(bpy.data.objects):
    if o is not ar and o.name not in [x[0] for x in OBJ]: bpy.data.objects.remove(o)
bpy.context.scene.collection.objects.link(ar) if ar.name not in bpy.context.scene.collection.objects else None
bpy.data.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=out,copy=True,compress=True); print('存',out)
