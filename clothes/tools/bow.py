# 蝴蝶结（教程 B4：结、两翼、两条飘带，翼挤出厚度、中间鼓、靠结处收拢起褶）。轮廓点全部量自原图 02（米，x 离中线，z 实高）
# 分件：结（固定）｜翼L/R｜飘带L/R（以后做实时布料：沿长度是规则网格，第 0 行缝在结里）｜领下带L/R（固定）
import numpy as np
from collar import crv, grid_faces
KZ=1.1415
KN=dict(w=.0113,h=.0132,d=.0085)
W_TOP=[(.0095,1.1512),(.0215,1.1530),(.0390,1.1522),(.0550,1.1468),(.0718,1.1352)]
W_OUT=[(.0718,1.1352),(.0700,1.1268),(.0672,1.1200),(.0655,1.1120),(.0622,1.1030),(.0572,1.0962)]
W_BOT=[(.0095,1.1306),(.0215,1.1232),(.0354,1.1108),(.0480,1.1010),(.0572,1.0962)]
T_IN=[(.0045,1.1330),(.0085,1.1190),(.0140,1.0850),(.0185,1.0560),(.0225,1.0300)]
T_OUT=[(.0125,1.1340),(.0190,1.1150),(.0300,1.0950),(.0410,1.0760),(.0540,1.0490)]
T_END=[(.0225,1.0300),(.0305,1.0332),(.0335,1.0372),(.0400,1.0388),(.0462,1.0412),(.0482,1.0462),(.0540,1.0490)]      # 斜切，中间一个小缺口
U_A=[(.070,1.183),(.047,1.172),(.026,1.1615),(.008,1.1525)]; U_B=[(.054,1.167),(.040,1.1545),(.024,1.1470),(.008,1.1400)]
import fit
if fit.DZ: KZ+=fit.DZ; W_TOP,W_OUT,W_BOT,T_IN,T_OUT,T_END,U_A,U_B=([(x,z+fit.DZ) for x,z in q] for q in(W_TOP,W_OUT,W_BOT,T_IN,T_OUT,T_END,U_A,U_B))
def poly(P,n):
    P=np.asarray(P,float); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; u=np.linspace(0,s[-1],n+1); return np.stack([np.interp(u,s,P[:,k]) for k in(0,1)],1)
def coons(L,R,B,T):
    m,n=len(L)-1,len(B)-1; u=np.linspace(0,1,n+1)[None,:,None]; v=np.linspace(0,1,m+1)[:,None,None]
    return L[:,None]*(1-u)+R[:,None]*u+B[None]*(1-v)+T[None]*v-(B[0]*(1-u)*(1-v)+B[-1]*u*(1-v)+T[0]*(1-u)*v+T[-1]*u*v)
def base(surf,x,z): return surf(float(x),float(z))
def wing(sx,y0,surf,nu=16,nv=10):
    """前后两层合成一个鼓的布圈：上下边、外缘合拢，靠结处收成三道褶"""
    b,t=crv(W_BOT,nu,2),crv(W_TOP,nu,2); k=np.linspace(0,1,nv+1); L=np.stack([np.interp(k,[0,1],[b[0,0],t[0,0]]),np.interp(k,[0,1],[b[0,1],t[0,1]])],1); R=crv(W_OUT,nv,2)[::-1]
    G=coons(L,R,b,t)                                                         # [v 下→上, u 结→外]
    u=np.linspace(0,1,nu+1)[None]; v=np.linspace(-1,1,nv+1)[:,None]
    D=(.0045+.0095*np.sin(np.pi*np.clip(u,0,1)**.8)**.9*(1-.25*u))*(1-np.abs(v)**2.6)**.6*(1-u**6*.75)
    pl=.0021*np.cos(v*np.pi*2.6+.5)*np.exp(-u*3.2)*(1-np.abs(v)**4)+.0016*np.sin(v*np.pi*1.5+.6)*u**2*(1-np.abs(v)**4)   # 靠结的褶、外缘的微波
    yc=y0-.0055-.0035*np.sin(np.pi*u*.8)+.006*u**2                                    # 翼的中面：从结出来先往前拱，外头略往后垂
    f=yc-D-pl; bk=yc+D*.55; edge=(np.abs(v)>.999)|(u>.999); f=np.where(edge,yc,f); bk=np.where(edge,yc,bk)
    A=np.stack([sx*G[...,0],f*np.ones_like(G[...,0]),G[...,1]],-1); B=np.stack([sx*G[...,0],bk*np.ones_like(G[...,0]),G[...,1]],-1)
    for q in(A,B): 
        for i in range(q.shape[0]):
            for j in range(q.shape[1]): q[i,j,1]=min(q[i,j,1],base(surf,q[i,j,0],q[i,j,2])-(.0032 if q is B else .0040))
    n=A.shape[0]*A.shape[1]; I=np.arange(n).reshape(A.shape[:2]); J=I+n; J[0]=I[0]; J[-1]=I[-1]; J[:,-1]=I[:,-1]                   # 边上两层共点
    F=np.r_[grid_faces(I),grid_faces(J)[:,::-1]]; F=F if sx>0 else F[:,::-1]; return np.r_[A.reshape(-1,3),B.reshape(-1,3)],F,A
def leaf(sx,A):
    """翼根部那片深色的里侧（原图 02 靠结处的叶形）：贴在翼面上，比翼面高 0.35 毫米"""
    nv,nu=A.shape[0]-1,A.shape[1]-1; n,m=10,4; G=np.empty((n+1,m+1,3)); 
    def at(u,v):
        a,b=np.clip(v,0,1)*nv,np.clip(u,0,1)*nu; i,j=min(int(a),nv-1),min(int(b),nu-1); p,q=a-i,b-j; return (A[i,j]*(1-p)+A[i+1,j]*p)*(1-q)+(A[i,j+1]*(1-p)+A[i+1,j+1]*p)*q
    for i in range(n+1):
        s=i/n; u=.02+.42*s; c=.60-.20*s**1.4; w=.115*np.sin(np.pi*(s*.93+.07)**.75)**.8
        for j in range(m+1): G[i,j]=at(u,c+w*(2*j/m-1))-(0,.0011,0)
    return G
def knot(y0,nz=8,na=16):
    """结：圆角方块，上下略宽、中间略收，正面一道浅竖褶"""
    V=[]
    for i in range(nz+1):
        w=-1+2*i/nz; e=(1-abs(w)**6*.35); sq=.94+.08*w*w
        for k in range(na):
            a=2*np.pi*k/na; c,s=np.cos(a),np.sin(a); X=KN['w']*sq*e*np.sign(c)*abs(c)**.45; V.append((X,y0-.0075+KN['d']*e*np.sign(s)*abs(s)**.55+(.0008*np.exp(-((X-.002)/.0025)**2) if s<-.3 else 0),KZ+KN['h']*w))
    I=np.arange(len(V)).reshape(-1,na); J=np.roll(I,-1,1); F=np.stack([I[:-1],J[:-1],J[1:],I[1:]],-1).reshape(-1,4); cap=[]
    for r,fl in((I[0],1),(I[-1],0)):
        for k in range(na//2-1): q=[r[k],r[k+1],r[na-2-k],r[na-1-k]]; cap.append(q[::-1] if fl else q)
    return np.array(V),np.r_[F,np.array(cap)]
def tail(sx,surf,nl=16,nw=12):
    """飘带：上端收在结里，中间一道斜褶，下端斜切带缺口。返回规则网格 [沿长度, 内→外]"""
    a,b=crv(T_IN,nl,2),crv(T_OUT,nl,2); t0=poly([T_IN[0],T_OUT[0]],nw); G=coons(a,b,t0,poly(T_END,nw)); u=np.linspace(0,1,nl+1)[:,None]; v=np.linspace(0,1,nw+1)[None]
    r=.0042*np.exp(-((v-(.35+.25*u))/.20)**2)*np.exp(-u*1.7)+.0022*np.sin(np.pi*(v*1.3+.35*u))*u                    # 结下的褶、尾端的微翻
    Y=np.array([[base(surf,sx*G[i,j,0],G[i,j,1]) for j in range(nw+1)] for i in range(nl+1)])
    for _ in range(12): Y[1:-1]=.25*Y[:-2]+.5*Y[1:-1]+.25*Y[2:]; Y[:,1:-1]=.25*Y[:,:-2]+.5*Y[:,1:-1]+.25*Y[:,2:]
    return np.stack([sx*G[...,0],Y-.0042-r-.0035*np.exp(-u*5),G[...,1]],-1)
def under(sx,surf,n=10,m=4):
    A,B=crv(U_A,n,2),crv(U_B,n,2); G=np.empty((n+1,m+1,3))
    for i in range(n+1):
        for j in range(m+1): x,z=A[i]+(B[i]-A[i])*j/m; G[i,j]=(sx*x,base(surf,sx*x,z)-.0026-.0010*np.sin(np.pi*j/m),z)
    for _ in range(4): G[1:-1,:,1]=.25*G[:-2,:,1]+.5*G[1:-1,:,1]+.25*G[2:,:,1]
    return G
def build(surf):
    y0=min(surf(x,z) for x in(-.008,0,.008) for z in(KZ-.012,KZ,KZ+.012))-.0035; o={}
    def g(G,s): F=grid_faces(np.arange(G.shape[0]*G.shape[1]).reshape(G.shape[:2])); return G.reshape(-1,3),(F if s>0 else F[:,::-1])
    for n,s in(('L',1),('R',-1)):
        V,F,A=wing(s,y0,surf); o['翼'+n]=(V,F); o['翼里'+n]=g(leaf(s,A),s); o['飘带'+n]=g(tail(s,surf),s); o['领下带'+n]=g(under(s,surf),s)
    o['结']=knot(y0); return o
