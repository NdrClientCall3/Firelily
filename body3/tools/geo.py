# 建网公用：点表、面、环桥接、按目标曲面反解控制点（细分后正好落在目标上）
import numpy as np, cc
class Net:
    def __init__(s): s.V=[]; s.F=[]; s.part=[]; s.mat=[]; s.fix={}; s.lim={}
    def v(s,p,fix=False):
        s.V.append(np.array(p,float)); i=len(s.V)-1
        if fix: s.fix[i]=np.array(p,float)
        return i
    def ring(s,Q,fix=False): return [s.v(p,fix) for p in Q]
    def face(s,a,b,c,d,part,mat): s.F.append([a,b,c,d]); s.part.append(part); s.mat.append(mat)
    def strip(s,A,B,part,mat,closed=False,flip=False):
        """A 在上 B 在下；从外面看，编号从左到右递增"""
        n=len(A); 
        for i in range(n if closed else n-1):
            j=(i+1)%n; q=[A[i],B[i],B[j],A[j]]
            if flip: q=q[::-1]
            s.face(*q,part,mat)
    def solve(s,it=6):
        T=np.array(s.V); n=len(T); cen=[i for i in range(n) if abs(T[i,0])<1e-9]
        idx,sg,G,mp=cc.mirror(n,s.F,cen); sx=np.where(sg==0,1,sg); P=T.copy(); fx=np.array(list(s.fix),int)
        def surf(P):                                          # 控制点 -> 细分两档后原点的位置
            X=P[idx].copy(); X[:,0]*=sx; X,G1=cc.subdiv(G,X); X,_=cc.subdiv(G1,X); return X[:n]
        for _ in range(it):
            P+=.9*(T-surf(P))
            e=P-T; l=np.linalg.norm(e,axis=1,keepdims=True)+1e-12; lim=np.array([s.lim.get(i,.008) for i in range(n)])[:,None]; P=T+e*np.minimum(1,lim/l)      # 控制点最多离曲面这么远，免得折面
            if len(fx): P[fx]=np.array([s.fix[i] for i in fx])
            P[cen,0]=0
        s.P=P; return P
    def save(s,p):
        F=np.array(s.F); u=np.unique(F); m=np.full(len(s.V),-1); m[u]=np.arange(len(u)); s.map=m      # 去掉没用到的点
        np.savez(p,P=s.P[u],F=m[F],part=np.array(s.part),mat=np.array(s.mat),T=np.array(s.V)[u])
def sup(th,n): 
    """超椭圆角参数：返回 (sin 向, cos 向)"""
    c,k=np.cos(th),np.sin(th); return np.sign(k)*np.abs(k)**(2/n), np.sign(c)*np.abs(c)**(2/n)
def half_ring(a,yf,yc,yb,z,n,cols=(6,7,8),N=15,nb=None,ys=None):
    """躯干半圈：0 前中 → N-1 后中；弧长均匀，cols 只为兼容"""
    def arc(d,m,nn,rev):
        t=np.linspace(0,np.pi/2,400); X,C=sup(t,nn); x=a*X; y=yc+d*C; L=np.r_[0,np.cumsum(np.hypot(np.diff(x),np.diff(y)))]; q=np.linspace(0,L[-1],m+1); return np.stack([np.interp(q,L,x),np.interp(q,L,y)],1)
    f=arc(yf-yc,N//2,n,0); b=arc(yb-yc,N//2,nb or n,1)[::-1]; Q=np.r_[f,b[1:]]
    if ys is not None:                                   # 侧缝放在 y=ys，前后各自等弧长
        f=arc(yf-yc,300,n,0); b=arc(yb-yc,300,nb or n,1)[::-1]; C=np.r_[f,b[1:]]; L=np.r_[0,np.cumsum(np.hypot(*np.diff(C,axis=0).T))]
        s0=L[np.argmin(np.abs(C[:,1]-ys)+(C[:,0]<a*.7)*9)]; q=np.r_[np.linspace(0,s0,N//2+1),np.linspace(s0,L[-1],N//2+1)[1:]]; Q=np.stack([np.interp(q,L,C[:,k]) for k in(0,1)],1)
    Q[0,0]=Q[-1,0]=0
    return np.c_[Q,np.full(len(Q),z) if np.ndim(z)==0 else z]
def interp(T,z):
    T=np.array(sorted(T)); 
    from scipy.interpolate import PchipInterpolator as Pc
    return Pc(T[:,0],T[:,1:])(z)

def plate(N,v,G,Nm,part,skirt=.0009,out=.00035):
    """指甲片：G[行][列] 甲面点（已在皮肤上方），Nm 朝外法线；四周折下一圈薄边埋进皮肤。v(p) 建点"""
    G=np.array(G); Nm=np.array(Nm); R,C=G.shape[:2]; I=[[v(p) for p in r] for r in G]
    for a,b in zip(I,I[1:]): N.strip(a,b,part,0)
    per=[(0,c) for c in range(C)]+[(r,C-1) for r in range(1,R)]+[(R-1,c) for c in range(C-2,-1,-1)]+[(r,0) for r in range(R-2,0,-1)]
    cen=G.reshape(-1,3).mean(0); S=[]
    for r,c in per: d=G[r,c]-cen; n=Nm[r,c]; d=d-n*(d@n); d/=np.linalg.norm(d)+1e-9; S.append(v(G[r,c]+d*out-n*skirt))
    m=len(per)
    for k in range(m): a,b=per[k],per[(k+1)%m]; N.face(I[a[0]][a[1]],I[b[0]][b[1]],S[(k+1)%m],S[k],part,0)
