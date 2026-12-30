# 公用：静止形状、镜像、细分矩阵、骨架、线性蒙皮（和网页一样：骨头静止时都和世界平行）、修正形变的驱动。坐标是 Blender 的（Z 上，脸朝 -Y，左 +X）
import os,sys,json,hashlib,numpy as np,scipy.sparse as sp
H=os.path.dirname(os.path.abspath(__file__)); B2=os.path.dirname(H); MD=os.path.dirname(B2); sys.path.insert(0,H); import cc
OD=os.environ.get('FL_OUT',H).replace('\\','/'); TP=OD+'/tmp'; os.makedirs(TP,exist_ok=True)      # 中间文件和结果都放 FL_OUT（默认就是本文件夹）
R=np.load(TP+'/raw.npz'); PH=R['P'].copy(); NAME=[str(x) for x in R['n']]; IX={n:i for i,n in enumerate(NAME)}; NH=len(PH); FH=[list(map(int,f)) for f in R['F']]
CEN=[i for i in range(NH) if abs(PH[i,0])<1e-6]; idx,sg,FC,mp=cc.mirror(NH,FH,CEN); N=len(idx); SGN=np.where(sg==0,0,sg)      # 整体控制网 = 半边在前，镜像点接在后
def full(X): Y=X[idx].copy(); Y[:,0]*=SGN; return Y
P0=full(PH); MN=[str(m) for m in R['mats']]; _mt=np.array([['form','skin','nail'].index(m) if m in('form','skin','nail') else 1 for m in MN])[R['mat']]; _mf=TP+'/mat.npy'; _mt=np.load(_mf) if os.path.exists(_mf) and len(np.load(_mf))==len(_mt) else _mt; MATC=np.r_[_mt,_mt];      # 0 布面 1 皮肤 2 甲片
MIR=np.empty(N,int)
for i in range(NH): MIR[i]=mp[i]; MIR[mp[i]]=i
def _op():
    """整体控制网 → 细分一档并落到极限面的线性矩阵（和 Blender 细分修改器一致）"""
    f=TP+'/S_%s.npz'%hashlib.md5(repr((N,FH)).encode()).hexdigest()[:10]      # 拓扑变了自动重算
    if os.path.exists(f): z=np.load(f+'x.npz'); return sp.load_npz(f),z['F']
    Fq=np.array(FC); ne_=cc.edges_of(FC); ek=np.array(list(ne_)); eid={tuple(e):i for i,e in enumerate(ek.tolist())}; nf,ne=len(Fq),len(ek); r4=np.repeat(np.arange(nf),4)
    Fp=sp.csr_matrix((np.full(4*nf,.25),(r4,Fq.ravel())),(nf,N)); Md=sp.csr_matrix((np.full(2*ne,.5),(np.repeat(np.arange(ne),2),ek.ravel())),(ne,N)); bd=np.array([len(v)==1 for v in ne_.values()]); EF=sp.csr_matrix((np.ones(sum(map(len,ne_.values()))),([i for i,v in enumerate(ne_.values()) for _ in v],[f for v in ne_.values() for f in v])),(ne,nf))
    Ep=sp.diags(np.where(bd,1,.5))@Md+sp.diags(np.where(bd,0,.25))@EF@Fp; VF=sp.csr_matrix((np.ones(4*nf),(Fq.ravel(),r4)),(N,nf)); k_=np.asarray(VF.sum(1)).ravel(); VE=sp.csr_matrix((np.ones(2*ne),(ek.ravel(),np.repeat(np.arange(ne),2))),(N,ne)); kv=np.maximum(k_,1); isb=np.zeros(N,bool); isb[ek[bd].ravel()]=True
    Vi=sp.diags(1/kv**2)@(VF@Fp)+sp.diags(2/kv**2)@(VE@Md)+sp.diags((kv-3)/kv); be=ek[bd]; Vb=.75*sp.eye(N)+sp.csr_matrix((np.full(2*len(be),.125),(np.r_[be[:,0],be[:,1]],np.r_[be[:,1],be[:,0]])),(N,N)); Vp=sp.diags((~isb)*1.)@Vi+sp.diags(isb*1.)@Vb
    G=np.array([[f[t],N+eid[(min(f[t],f[(t+1)%4]),max(f[t],f[(t+1)%4]))],N+ne+i,N+eid[(min(f[t],f[t-1]),max(f[t],f[t-1]))]] for i,f in enumerate(FC) for t in range(4)]); A=sp.vstack([Vp,Ep,Fp]).tocsr(); n=A.shape[0]
    E=cc.edges_of([list(g) for g in G]); I,J,V=[],[],[]; nb=[[] for _ in range(n)]; bn=[[] for _ in range(n)]
    for (a,b),f_ in E.items():
        nb[a].append(b); nb[b].append(a)
        if len(f_)==1: bn[a].append(b); bn[b].append(a)
    op=[[] for _ in range(n)]
    for g in G:
        for k in range(4): op[g[k]].append(g[(k+2)%4])
    for i in range(n):
        if bn[i]: w=[(i,4/6)]+[(j,1/6) for j in bn[i]]
        else: k=len(nb[i]); w=[(i,k*k/(k*(k+5)))]+[(j,4/(k*(k+5))) for j in nb[i]]+[(j,1/(k*(k+5))) for j in op[i]]
        for j,x in w: I.append(i); J.append(j); V.append(x)
    S=(sp.csr_matrix((V,(I,J)),(n,n))@A).tocsr(); sp.save_npz(f,S); np.savez(f+'x.npz',F=G); return S,G
S,FQ=_op(); HI0=S@P0; NHI=len(HI0); MATQ=np.repeat(MATC,4)
MIRH=None
def mirh():
    global MIRH
    if MIRH is None:
        from scipy.spatial import cKDTree
        d,i=cKDTree(HI0).query(HI0*[-1,1,1]); assert d.max()<1e-6,d.max(); MIRH=i
    return MIRH
def rot(a,d):
    a=np.array(a,float); a/=np.linalg.norm(a); t=np.radians(d); K=np.array([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]]); return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
def web(p): return [round(float(p[0]),5),round(float(p[2]),5),round(float(-p[1]),5)]
def unweb(p): return np.array([p[0],-p[2],p[1]],float)
NM=json.load(open(MD+'/rig/names.json',encoding='utf8')); BN=[b for b in NM if not(b.startswith('hair') or b=='bang')]; PA={b:NM[b] for b in BN}; BI={b:i for i,b in enumerate(BN)}
RJ=OD+'/rig.json'; HD,TL={},{}
if os.path.exists(RJ):
    for b,x in json.load(open(RJ,encoding='utf8')).items(): HD[b]=unweb(x['head']); TL[b]=unweb(x['tail'])
def fk(pose,move=(0,0,0)):
    """pose: {骨: 3x3 局部旋转}。返回每根骨 (R,t)：x' = R x + t"""
    M={}; move=pose.get('_move',move)                  # '_move'：骨盆整体移动（米）
    for b in BN:
        r=pose.get(b,np.eye(3)); h=HD[b]; T=(r,h-r@h)
        if PA[b]: q=M[PA[b]]; T=(q[0]@T[0],q[0]@T[1]+q[1])
        elif np.any(move): T=(T[0],T[1]+np.array(move))
        M[b]=T
    return np.array([M[b][0] for b in BN]),np.array([M[b][1] for b in BN])
def blend(W,Rm,tm): return np.einsum('vb,bij->vij',W,Rm),W@tm
def lbs(X,W,pose,move=(0,0,0),D=None,N_=None):
    Rm,tm=fk(pose,move); A,t=blend(W,Rm,tm); Y=np.einsum('vij,vj->vi',A,X if D is None else X+D)+t
    if N_ is None: return Y
    n=np.einsum('vij,vj->vi',A,N_); return Y,n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
def rotvec(r,ax=None):
    """局部旋转 → 轴角（度）；ax 给了就先去掉绕 ax 的自转（q = 摆 · 自转）"""
    q=quat(r)
    if ax is not None:
        d=q[1:]@ax; t=np.r_[q[0],ax*d]; k=np.linalg.norm(t)
        if k>1e-8: t/=k; q=qm(q,t*[1,-1,-1,-1])
    if q[0]<0: q=-q
    l=np.linalg.norm(q[1:]); return np.zeros(3) if l<1e-9 else q[1:]/l*np.degrees(2*np.arctan2(l,q[0]))
def quat(m):
    w=np.sqrt(max(0,1+np.trace(m)))/2
    if w>1e-3: return np.r_[w,(m[2,1]-m[1,2])/4/w,(m[0,2]-m[2,0])/4/w,(m[1,0]-m[0,1])/4/w]
    v,V=np.linalg.eigh((m+m.T)/2); return np.r_[0,V[:,-1]]
def qm(a,b): return np.r_[a[0]*b[0]-a[1:]@b[1:],a[0]*b[1:]+b[0]*a[1:]+np.cross(a[1:],b[1:])]
def drive(keys,pose):
    """照网页 motion.js 的 correct()：键 {bone,axis(网页坐标),curve}"""
    o={}
    for k,c in keys.items():
        b=c['bone']; r=pose.get(b)
        if r is None: a=0.
        else: tw=(TL[b]-HD[b]) if b[:4] in('uarm','thig') else None; a=float(rotvec(r,None if tw is None else tw/np.linalg.norm(tw))@(unweb(c['axis'])/np.linalg.norm(c['axis'])))
        q=np.array(c['curve'],float); o[k]=float(np.interp(a,q[:,0],q[:,1]))
    return o
def vnormals(X,F=FQ):
    F=np.asarray(F); q=X[F]; n=np.cross(q[:,2]-q[:,0],q[:,3]-q[:,1]); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-15; o=np.zeros_like(X)
    for k in range(4):
        a=q[:,(k+1)%4]-q[:,k]; c=q[:,k-1]-q[:,k]; w=np.arccos(np.clip((a*c).sum(1)/(np.linalg.norm(a,axis=1)*np.linalg.norm(c,axis=1)+1e-15),-1,1)); np.add.at(o,F[:,k],n*w[:,None])
    return o/(np.linalg.norm(o,axis=1,keepdims=True)+1e-15)
def section(X,F,p,n,keep=None):
    """平面（过 p、法线 n）切网格，返回截线上的点"""
    F=np.asarray(F); E=np.unique(np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,3]],F[:,[3,0]]]),1),axis=0); s=(X-p)@n; m=(s[E[:,0]]<0)!=(s[E[:,1]]<0)
    if keep is not None: m&=keep[E].all(1)
    a,b=E[m].T; t=s[a]/(s[a]-s[b]); return X[a]+(X[b]-X[a])*t[:,None]
def areac(Q,n):
    """截线点按角度排好，算面积和形心（截面近似星形）"""
    u=np.cross(n,[0,0,1.] if abs(n[2])<.9 else [1.,0,0]); u/=np.linalg.norm(u); v=np.cross(n,u); c=Q.mean(0)
    for _ in range(3):
        q=np.stack([(Q-c)@u,(Q-c)@v],1); o=np.argsort(np.arctan2(q[:,1],q[:,0])); q=q[o]; r=np.roll(q,-1,0); k=q[:,0]*r[:,1]-q[:,1]*r[:,0]; A=k.sum()/2; m=((q+r)*k[:,None]).sum(0)/(6*A); c=c+u*m[0]+v*m[1]
    return A,c
SM=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
