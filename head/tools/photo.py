# 明暗：从参考学球谐 matcap；把明暗差线性化成控制点位移
import numpy as np, cams, fit
from shade import basis
from img import load
import os
import os as _o
R=_o.path.join(_o.path.dirname(_o.path.abspath(__file__)),'..','..','refs','泥塑',''); _im={}
def refim(f,blur=2):
    if (f,blur) not in _im:
        a=load(R+f)
        for _ in range(blur*2):
            a=np.pad(a,((1,1),(1,1),(0,0)),'edge'); a=(a[:-2,1:-1]+a[2:,1:-1]+a[1:-1,:-2]+a[1:-1,2:]+4*a[1:-1,1:-1])/8
        _im[(f,blur)]=a
    return _im[(f,blur)]
def bil(a,u,v):
    u=np.clip(u,0,a.shape[1]-2);v=np.clip(v,0,a.shape[0]-2); x=u.astype(int);y=v.astype(int);fx=(u-x)[:,None];fy=(v-y)[:,None]
    return a[y,x]*(1-fx)*(1-fy)+a[y,x+1]*fx*(1-fy)+a[y+1,x]*(1-fx)*fy+a[y+1,x+1]*fx*fy
# 参考图上不可信的像素区（眼、眉、睫毛、嘴线、耳朵、锁骨以下）
BAD={'q0':[(72,172,355,379),(243,344,355,379),(72,172,394,467),(243,346,394,467),(0,80,396,516),(336,410,396,516),(182,234,532,546),(0,407,585,900)],
'q1':[(530,642,355,379),(700,790,355,379),(518,630,394,467),(690,790,394,467),(400,502,396,520),(645,690,532,546),(400,790,612,900),(520,680,590,620)],
'q2':[(945,1060,355,379),(1112,1190,355,379),(938,1048,394,467),(1098,1190,394,467),(790,900,396,520),(1060,1100,532,546),(790,1184,612,900),(900,1060,590,620)],
'q3':[(1494,1558,355,379),(1480,1545,398,466),(1318,1396,402,514),(1540,1600,530,550),(1184,1600,650,900),(1395,1440,588,615)],
'p0':[(72,172,412,430),(243,344,412,430),(68,172,438,510),(243,346,438,510),(0,80,396,520),(336,410,396,520),(180,236,578,592),(0,407,610,900)],
'p1':[(530,645,396,416),(702,790,384,404),(520,634,426,498),(694,790,416,490),(400,506,410,526),(640,692,562,578),(400,790,625,900)],
'p2':[(848,955,318,349),(1024,1132,318,349),(845,952,360,436),(1026,1134,360,436),(790,868,404,522),(1110,1184,404,522),(960,1020,488,503),(790,1184,560,900)],
'p3':[(1530,1600,345,470),(1395,1462,400,514),(1184,1600,650,900),(1420,1540,560,615)]}
def samples(S,P,vn,pat,nmin=.12):
    """返回可见细分点：编号、相机法线、参考颜色、投影矩阵"""
    V=S.pos(P); F=S.F; Fn=S.fnormal(V); A=Fn/np.linalg.norm(Fn,axis=1,keepdims=True)
    N=np.zeros_like(V); 
    for i in range(4): np.add.at(N,F[:,i],A)
    N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9
    c=cams.CAM[vn]; a,b,w=fit.proj_mat(c); s=c['scale']; M=np.stack([a/s,-b/s,w]); n=N@M.T
    u=V@a+c['u0'];v=V@b+c['v0'];d=V@w
    # z 缓冲：面上撒点，2 像素格
    Z=np.full((460,820),-1e9); g=[(.17,.17),(.5,.17),(.83,.17),(.17,.5),(.5,.5),(.83,.5),(.17,.83),(.5,.83),(.83,.83)]
    for p,q in g:
        X=lambda t:(1-p)*(1-q)*t[F[:,0]]+p*(1-q)*t[F[:,1]]+p*q*t[F[:,2]]+(1-p)*q*t[F[:,3]]
        np.maximum.at(Z,(np.clip(X(v)//2,0,459).astype(int),np.clip(X(u)//2,0,819).astype(int)),X(d))
    vis=(d>Z[np.clip(v//2,0,459).astype(int),np.clip(u//2,0,819).astype(int)]-5)&(n[:,2]>nmin)&pat
    for x0,x1,y0,y1 in BAD[vn]: vis&=~((u>x0)&(u<x1)&(v>y0)&(v<y1))
    i=np.where(vis)[0]; return i,n[i],bil(refim(c['img']),u[i],v[i]),M,V,N
def learn(S,P,pat,views='q0 q1 q2 q3'.split(),lam=2.):
    X=[];Y=[]
    for vn in views:
        i,n,c,_,_,_=samples(S,P,vn,pat); X.append(basis(n));Y.append(c)
    X=np.concatenate(X);Y=np.concatenate(Y); W=np.ones(len(X))
    for _ in range(4):
        A=X*W[:,None]; C=np.linalg.solve(A.T@X+lam*np.eye(X.shape[1]),A.T@Y); r=np.abs(X@C-Y).max(1); W=1/(1+(r/.04)**2)
    np.savez('tmp/matcap.npz',C=C); return C,np.sqrt(((X@C-Y)**2).mean())
def rows(S,P,vn,pat,C,step=1e-3):
    """明暗残差对细分点位置的线性化 -> 对控制点。返回 A(m×3n), b"""
    i,n,c,M,V,N=samples(S,P,vn,pat,.25); lum=c.mean(1); CL=C.mean(1); I0=basis(n)@CL
    # dI/dn
    G=np.stack([(basis(n+np.eye(3)[k]*step)@CL-I0)/step for k in range(3)],1); G-= (G*n).sum(1,keepdims=True)*n; gw=G@M     # 世界(X,f,Z)里的梯度
    # 每点法线近似：该点邻面对角线叉积之和。取面法线线性化 n~Σ (V2-V0)x(V3-V1)/|.|
    pos=-np.ones(len(V),int); pos[i]=np.arange(len(i)); m=len(i); k=S.n; A=np.zeros((m,3*k)); ln=np.zeros(m)
    F=S.F; d1=V[F[:,2]]-V[F[:,0]]; d2=V[F[:,3]]-V[F[:,1]]; Fn=np.cross(d1,d2); L=np.linalg.norm(Fn,axis=1); 
    cnt=np.zeros((len(V),3)); 
    for q in range(4): np.add.at(cnt,F[:,q],Fn/L[:,None])
    ln=np.linalg.norm(cnt,axis=1)
    import scipy.sparse as sp; D=[[] for _ in range(3)]; nv=len(V); RR=[];CC_=[]
    for q in range(4):
        p=pos[F[:,q]]; ok=p>=0; p=p[ok]; f=F[ok]; g=gw[p]/ln[S.F[ok,q]][:,None]/L[ok][:,None]
        # g·(d(d1)×d2 + d1×d(d2)) = d(d1)·(d2×g) + d(d2)·(g×d1)
        a1=np.cross(d2[ok],g); a2=np.cross(g,d1[ok])
        for ax in range(3):
            for col,sg,a in((2,1,a1),(0,-1,a1),(3,1,a2),(1,-1,a2)):
                D[ax].append(sg*a[:,ax])
                if ax==0: RR.append(p);CC_.append(f[:,col])
    for ax,B in enumerate((S.Mx,S.My,S.My)): A[:,ax*k:(ax+1)*k]=sp.csr_matrix((np.concatenate(D[ax]),(np.concatenate(RR),np.concatenate(CC_))),(m,nv))@B
    return A,lum-I0,i
