# 弯曲目标：把静止形状填成四面体软体，骨头周围钉住，关节转到位后解一个“尽量不变形 + 体积不变 + 折处不互穿”的平衡，得到这个角度该有的样子
# 全部按静止形状算（截面、骨架），换形状直接重跑。python fem.py 关节 角度… → tmp/f_关节_角度.npz（V：细分点序号，T：目标位置）
import sys; from core import *; from poses import *; from scipy.spatial import Delaunay,cKDTree; from scipy.sparse.linalg import splu
w=np.load(TP+'/w.npz'); WH=w['WH']; NR=vnormals(HI0)
def seg(P,a,b): d=b-a; t=np.clip((P-a)@d/(d@d),0,1); return np.linalg.norm(P-a-t[:,None]*d,axis=1),(P-a)@d/(d@d)
# 关节表：范围半径 L（离关节多远以外整圈钉住）、网格 h、骨芯 [(骨,从,到,半径)]、弯折时夹起来的方向 fold、姿势函数
def tbl(j,a):
    hip,kn,sh,el=HD['thighL'],HD['shinL'],HD['uarmL'],HD['farmL']
    if j=='hip': return dict(c=hip,L=.225,h=.0095,core=[('thighL',.22,1.,.022)],pel=True,pose=both(leg(a)),bone='thighL',fold=-Y,mid=True,seat=a==90)
    if j=='knee': return dict(c=kn,L=.150,h=.0078,core=[('thighL',0,.90,.017),('shinL',.09,1.,.016)],pose=leg(k=a),bone='shinL',fold=Y,patella=True)
    if j=='elbow': return dict(c=el,L=.100,h=.0052,core=[('uarmL',0,.93,.010),('farmL',.07,1.,.010)],pose={'farmL':rot(EL,a)},bone='farmL',fold=-Y)
    if j=='ankle': return dict(c=HD['footL'],L=.105,h=.0065,core=[('shinL',0,.93,.011),('footL',.10,1.,.010)],pose=leg(a=a),bone='footL',fold=None)
    if j=='wrist': return dict(c=HD['handL'],L=.060,h=.0036,core=[('farmL',0,.95,.007),('handL',.20,1.,.006)],pose={'handL':rot(WF,a)},bone='handL',fold=None)
    if j in('up','fwd'): return dict(c=sh,L=.150,h=.0085,core=[('uarmL',.17,1.,.013),('clavL',.15,.93,.007)],rib=True,mid=True,pose=both(arm(a=a) if j=='up' else arm(a=8,f=a)),bone='uarmL',fold=None)
def solve(j,a,it=220,mu=1.,lam=6.,verbose=True):
    if j=='hip': lam=14.; it=300                          # 胯体积保得更严
    t=tbl(j,a); c,L,h=t['c'],t['L'],t['h']; Rm,tm=fk(t['pose']); mid=t.get('mid'); X=HI0
    d=np.linalg.norm(X-c,axis=1); m=d<L*1.18
    if j in('hip',): m&=(X[:,0]>-1e-9)&~hand_arm()
    elif j in('up','fwd'): m&=(X[:,0]>-1e-9)
    elif j=='knee': m&=(X[:,0]>0)&~hand_arm()
    elif j=='ankle': m&=X[:,0]>0
    else: m&=X[:,0]>.12
    if j=='elbow': m&=hand_arm()
    vi=np.nonzero(m)[0]; P=X[vi]; Nn=NR[vi]; ns=len(P)
    lo,hi=P.min(0),P.max(0); g=[np.arange(lo[k]+(0 if (k==0 and mid) else h/2),hi[k],h) for k in range(3)]
    if mid: g[0]=np.arange(0,hi[0],h)
    Q=np.stack(np.meshgrid(*g,indexing='ij'),-1).reshape(-1,3); Q[:,1]+=((np.round(Q[:,2]/h).astype(int)%2)*h/2)
    f=np.isin(FQ,vi).all(1); fc=X[FQ[f]].mean(1); fn=np.cross(X[FQ[f][:,2]]-X[FQ[f][:,0]],X[FQ[f][:,3]]-X[FQ[f][:,1]]); fn/=np.linalg.norm(fn,axis=1,keepdims=True); SP=np.r_[P,fc]; SN=np.r_[Nn,fn]; kt=cKDTree(SP)
    def inside(q,e):
        dd,i=kt.query(q,k=3); s=((q[:,None]-SP[i])*SN[i]).sum(2); return (s.mean(1)<-e)
    Q=Q[inside(Q,.55*h)&(np.linalg.norm(Q-c,axis=1)<L*1.12)]; A=np.r_[P,Q]; D3=Delaunay(A+np.random.default_rng(1).normal(0,1e-7,A.shape)); T=D3.simplices
    Dm=np.stack([A[T[:,k]]-A[T[:,0]] for k in(1,2,3)],2); vol=np.linalg.det(Dm)/6; T[vol<0]=T[vol<0][:,[0,2,1,3]]; Dm=np.stack([A[T[:,k]]-A[T[:,0]] for k in(1,2,3)],2); vol=abs(vol); el_=np.max([np.linalg.norm(A[T[:,a_]]-A[T[:,b_]],axis=1) for a_ in range(4) for b_ in range(a_)],0)
    k=(vol>.012*el_**3/6)&(el_<4.2*h)&inside(A[T].mean(1),.02*h); T,Dm,vol=T[k],Dm[k],vol[k]; n=len(A); nt=len(T); G=np.linalg.inv(Dm); g4=np.concatenate([-G.sum(1,keepdims=True),G],1)    # nt,4,3
    rows=np.repeat(np.arange(3*nt),4); cols=np.repeat(T[:,None,:],3,1).ravel(); D=sp.csr_matrix((g4.transpose(0,2,1).ravel(),(rows,cols)),(3*nt,n))
    vn=vol/np.median(vol); vn=np.minimum(vn,4); Wt=np.repeat(vn,3)*(h**2); 
    # 初值：线性蒙皮（内部点用最近几个表面点的权重）
    dd,ii=cKDTree(P).query(A,k=8); wk=1/(dd+.004)**2; wk/=wk.sum(1,keepdims=True); WA=np.einsum('nk,nkb->nb',wk,WH[vi][ii]); WA[:ns]=WH[vi]; At,tt=blend(WA,Rm,tm); x=np.einsum('nij,nj->ni',At,A)+tt; x0=x.copy()
    kf=np.zeros(n); tg=x.copy(); rig=lambda b,q:q@Rm[BI[b]].T+tm[BI[b]]
    for b,s0,s1,r in t['core']:
        q,s=seg(A,HD[b],TL[b]); on=(q<r)&(s>s0)&(s<s1); tg[on]=rig(b,A[on]); kf[on]=30
    if t.get('pel'):                                       # 骨盆芯：离表面一定深度、髋关节以上和居中的部分
        dep=cKDTree(P).query(A)[0]; on=(A[:,2]>c[2]-.030)&(A[:,0]<c[0]*.80)&(dep>.030); on|=(A[:,2]>c[2]+.040)&(dep>.026); tg[on]=rig('hips',A[on]); kf[on]=30
    if t.get('rib'):
        dep=cKDTree(P).query(A)[0]; on=(A[:,0]<c[0]*.70)&(dep>.012)&(A[:,2]<c[2]+.012); tg[on]=rig('chest',A[on]); kf[on]=30
    far=np.linalg.norm(A-c,axis=1); on=far>L*.93; tg[on]=x0[on]; kf[on]=np.maximum(kf[on],20*SM(far[on],L*.93,L*1.05)+2)
    if t.get('patella'):                                   # 膝盖骨：弯起来时被大腿骨前端顶住，膝头是圆的一块
        fr=A[:,1]<c[1]-.012; q=np.linalg.norm((A-np.array([c[0],c[1]-.018,c[2]+.010]))*[1,.9,1],axis=1); on=(q<.013)&(kf==0); R2=rot(X_,a*.5); pv=c; tg[on]=(rig('thighL',A[on])-rig('thighL',c[None]))@np.eye(3)@rel(Rm,'thighL',a*.45).T+rig('thighL',c[None]); kf[on]=6
    if j=='elbow': pass
    mx=np.zeros(n,bool)
    if mid: mx=A[:,0]<1e-6
    kc=np.zeros(n); pl=None
    if t['fold'] is not None:                              # 折处的对分面：两边各守一边
        e=rot(t['pose'][t['bone']] @ np.eye(3) is None and X or axis_of(t['pose'][t['bone']]),ang_of(t['pose'][t['bone']])/2)@t['fold']; ax=axis_of(t['pose'][t['bone']]); nrm=np.cross(ax,e); nrm/=np.linalg.norm(nrm); q0=c
        s=(A-c)@(TL[t['bone']]-HD[t['bone']]); fd=(A-c)@t['fold']; bn=PA[t['bone']]; o_=rig(bn,c[None])[0]; sd=np.where(s>0,1,-1); probe=(rig(t['bone'],TL[t['bone']][None])[0]-o_)@nrm; sd=sd*np.sign(probe); cand=(fd>.012); kc[cand]=1.; pl=(o_,nrm,sd)
    ks=np.zeros(n); seat=None
    if t.get('seat'):                                      # 坐面：髋关节到臀后表面厚度的九成五处一块平面
        sm=(abs(X[:,2]-c[2])<.012)&(X[:,0]>.03)&~hand_arm(); dp=float(X[sm,1].max()-c[1]); seat=c[2]-np.clip(dp*.95,.077,.093); ks[:ns]=1.; 
        xw_=X[sm,0].max(); tl_=np.linalg.norm(TL['thighL']-HD['thighL']); s_b=c[2]-P[:,2]; nq=np.einsum('nij,nj->ni',At[:ns],Nn); nq/=np.linalg.norm(nq,axis=1,keepdims=True); wb=SM(-nq[:,2],.30,.95)*SM(P[:,0],.12*xw_,.48*xw_)*(1-SM(P[:,0],.62*xw_,1.0*xw_))*(1-SM(s_b,.30*tl_,.52*tl_)); bot=np.nonzero(wb>.01)[0]; wb=wb[bot]; tb=seat+(x0[bot,2]-seat)*SM(s_b[bot],.06,.48*tl_)      # 坐骨下面往下撑满到坐面，到大腿中段接回自然厚度
        if verbose: print('坐面离髋关节 mm',round(dp*1e3,1),'→',round((c[2]-seat)*1e3,1))
    km=np.where(mx,50,0.)+0; kx=np.where(np.ones(n,bool)&bool(mid),1.,0)*(~mx)
    B_=(D.T@sp.diags(Wt*(mu+lam)/ (mu+lam))@D)
    sc=float(np.median(B_.diagonal())); K=sc*(kf+kc*.8+ks*.8); base=B_+sp.diags(K+1e-6*sc)
    LUx=splu((base+sp.diags(sc*(km+kx*.5))).tocsc(),permc_spec='MMD_AT_PLUS_A',options=dict(SymmetricMode=True)); LU=splu(base.tocsc(),permc_spec='MMD_AT_PLUS_A',options=dict(SymmetricMode=True))
    a_=mu/(mu+lam)
    for q in range(it):
        F=(D@x).reshape(nt,3,3).transpose(0,2,1); U,s,V=np.linalg.svd(F); dt=np.linalg.det(U)*np.linalg.det(V); U[:,:,2]*=np.sign(dt)[:,None]; s=s.copy(); s[:,2]*=np.sign(dt)
        r=np.maximum(s,.05); dd_=np.zeros_like(r)
        for _ in range(6): z=r+dd_; C=z.prod(1)-1; gd=np.stack([z[:,1]*z[:,2],z[:,0]*z[:,2],z[:,0]*z[:,1]],1); dd_=((gd*dd_).sum(1)-C)[:,None]/(gd**2).sum(1)[:,None]*gd
        sg_=a_+(1-a_)*np.maximum(r+dd_,.05); Pm=np.einsum('tij,tj,tjk->tik',U,sg_,V)
        rhs=D.T@((Pm.transpose(0,2,1).reshape(-1,3))*Wt[:,None])+sc*kf[:,None]*tg+1e-6*sc*x
        y=x.copy()
        if pl is not None: s_=((x-pl[0])@pl[1])*pl[2]; y=x-np.minimum(s_-.0008,0)[:,None]*(pl[1][None]*pl[2][:,None])
        rhs+=sc*.8*kc[:,None]*y; y=x.copy()
        if seat is not None: y[:,2]=np.maximum(y[:,2],seat); y[bot,2]+=.7*wb*(tb-y[bot,2])
        rhs+=sc*.8*ks[:,None]*y
        xn=np.empty_like(x); xn[:,1]=LU.solve(rhs[:,1]); xn[:,2]=LU.solve(rhs[:,2]); rx=rhs[:,0]
        if mid: rx=rx+sc*kx*.5*np.maximum(x[:,0],.0012); xn[:,0]=LUx.solve(rx)
        else: xn[:,0]=LU.solve(rx)
        dl=np.abs(xn-x).max(); om=1.0 if q<8 else 1.6; x=x+om*(xn-x)
    if verbose: print(j,a,'点',ns,n,'四面体',nt,'最后一步 mm %.4f'%(dl*1e3),'体积比 %.3f'%(np.abs(np.linalg.det(np.stack([x[T[:,k]]-x[T[:,0]] for k in(1,2,3)],2))/6).sum()/vol.sum()),flush=True)
    np.savez(TP+'/f_%s_%d.npz'%(j,a),V=vi,T=x[:ns],L0=x0[:ns],fade=1-SM(np.linalg.norm(P-c,axis=1),L*.80,L*.97))
X_=X
def axis_of(r): v=rotvec(r); return v/np.linalg.norm(v)
def ang_of(r): return float(np.linalg.norm(rotvec(r)))
def rel(Rm,b,a): return rot(X,a)
_ha=None
def hand_arm():
    global _ha
    if _ha is None: _ha=WH[:,[i for i,b in enumerate(BN) if b[:4] in('uarm','farm','ftwL','ftwR','hand') or b[:2] in('ix','md','rg','lt','th') and b[:3]!='thi']].sum(1)>.6
    return _ha
if __name__=='__main__':
    for a in sys.argv[2:]: solve(sys.argv[1],int(a))
