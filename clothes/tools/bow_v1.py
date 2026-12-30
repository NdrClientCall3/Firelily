# 蝴蝶结（教程 B4）：中间结、左右两翼、两条飘带；另有从领下穿出来的两小段带子。尺寸量自原图 02
import numpy as np
from collar import crv, grid_faces
KZ=1.1415; KW,KH,KD=.0118,.0130,.0095                       # 结：中心高、半宽、半高、半厚
# 翼：离中心 x -> 上缘 z、下缘 z（相对结心）、半厚
WX=[.009,.018,.032,.048,.062,.071]; WT=[.0085,.0125,.0155,.0150,.0110,.0035]; WB=[-.0085,-.0150,-.0245,-.0345,-.0425,-.0440]; WD=[.0050,.0085,.0125,.0125,.0090,.0022]
NU,NV=8,12
# 飘带：中线 (x,z) 与半宽；末端斜剪，外短内长
TX=[(.006,-.010),(.011,-.034),(.0175,-.062),(.0255,-.0935),(.0325,-.103)]; TW=[.0062,.0090,.0120,.0150,.0160]; NTL,NTW=8,3
def col(a,x,X): 
    i=np.clip(np.searchsorted(X,x)-1,0,len(X)-2); return np.interp(x,X,a)
def smooth_tab(X,Y,n): q=crv(np.c_[X,Y],n,3); return q
def wing(sx,y0):
    """一只翼：扁鼓的闭合筒，靠结处收拢并起三道褶，外端合拢成竖边"""
    n=NU; xs=np.r_[WX[0],np.linspace(.015,WX[-1],n)]; f=lambda Y:np.interp(xs,*crv(np.c_[WX,Y],60,3).T); t,b,d=f(WT),f(WB),f(WD); V=[]
    for i,x in enumerate(xs):
        u=(x-xs[0])/(xs[-1]-xs[0]); c,h=(t[i]+b[i])/2,(t[i]-b[i])/2
        for k in range(NV):
            a=2*np.pi*k/NV; ca,sa=np.cos(a),np.sin(a); z=c+h*np.sign(ca)*abs(ca)**.8
            pl=1+(.30*(1-u)**1.5)*np.cos(3*np.pi*(z-c)/h)*(1 if sa<0 else .3)                      # 靠结处的褶
            y=d[i]*np.sign(sa)*abs(sa)**.75*pl; wav=.0022*np.sin(2.6*np.pi*(z-c)/h+.4)*u**3        # 外缘微波
            V.append((sx*(x+wav),y0-.004-.004*u+y,KZ+z))
    V=np.array(V); I=np.arange(len(V)).reshape(-1,NV); J=np.roll(I,-1,1); F=np.stack([I[:-1],J[:-1],J[1:],I[1:]],-1).reshape(-1,4); F=F if sx<0 else F[:,::-1]
    cap=[[I[-1][k],I[-1][(k+1)%NV],I[-1][NV-2-k],I[-1][NV-1-k]] for k in range(NV//2-1)]; 
    cap=[c if sx<0 else c[::-1] for c in cap]; return V,np.r_[F,np.array(cap)]
def knot(y0):
    """结：圆角方块，中间略收"""
    V=[]; nz,na=6,10
    for i in range(nz+1):
        w=-1+2*i/nz; r=(1-abs(w)**4*.45); sq=1+.10*w*w
        for k in range(na):
            a=2*np.pi*k/na; c,s=np.cos(a),np.sin(a); V.append((KW*sq*r*np.sign(c)*abs(c)**.6,y0-.0065+KD*r*np.sign(s)*abs(s)**.6,KZ+KH*w))
    V=np.array(V); I=np.arange(len(V)).reshape(-1,na); J=np.roll(I,-1,1); F=np.stack([I[:-1],J[:-1],J[1:],I[1:]],-1).reshape(-1,4)
    cap=[]; 
    for r,fl in((I[0],1),(I[-1],0)):
        for k in range(na//2-1): q=[r[k],r[k+1],r[na-2-k],r[na-1-k]]; cap.append(q[::-1] if fl else q)
    return V,np.r_[F,np.array(cap)]
def tail(sx,surf,th=.0012):
    q=crv(np.array(TX),60,3); w=np.interp(np.linspace(0,1,61),np.linspace(0,1,len(TW)),TW); G=np.empty((NTL+1,NTW+1,3))
    for i in range(NTL+1):
        t=i/NTL; k=int(round(t*60*.94)); 
        for j in range(NTW+1):
            v=-1+2*j/NTW                                         # -1 内侧 +1 外侧
            x=q[k,0]+v*w[k]; z=q[k,1]-v*.010*t**3 *(-1)+(-.0105*(-v)*t**2)*0; z=q[k,1]+v*.0105*t**2
            G[i,j]=(sx*x,surf(x,KZ+z)-.004-.0035*np.sin(np.pi*min(1,t*1.4)**.7)*(1-t*.5)-.0022*np.cos(np.pi*v)*(1-.4*t)*np.sin(np.pi*min(t*2,1)*.5),KZ+z)
    for _ in range(4): Y=G[...,1].copy(); Y[1:-1]=.25*Y[:-2]+.5*Y[1:-1]+.25*Y[2:]; Y[:,1:-1]=.25*Y[:,:-2]+.5*Y[:,1:-1]+.25*Y[:,2:]; G[...,1]=np.minimum(Y,G[...,1]+.001)
    return G
def under(sx,surf,n=5):
    """领下穿出来的带子：从领子边缘下面斜着收到结后面"""
    a=np.array([(.066,1.180),(.045,1.171),(.024,1.161),(.008,1.152)]); b=np.array([(.052,1.166),(.038,1.153),(.022,1.146),(.007,1.138)]); A,B=crv(a,n,2),crv(b,n,2); G=np.empty((n+1,3,3))
    for i in range(n+1):
        for j in range(3): x,z=A[i]+(B[i]-A[i])*j/2; G[i,j]=(sx*x,surf(x,z)-.0022-.0012*(j==1),z)
    return G
def build(surf):
    """surf(x,z)->衣身前表面 y。返回 {名: (V,F)}，飘带另给网格形状"""
    y0=min(surf(x,z) for x in(-.008,0,.008) for z in(KZ-.012,KZ,KZ+.012))-.004; o={}
    for n,s in(('L',1),('R',-1)): o['翼'+n]=wing(s,y0)
    o['结']=knot(y0)
    for n,s in(('L',1),('R',-1)):
        G=tail(s,surf); F=grid_faces(np.arange(G.shape[0]*G.shape[1]).reshape(G.shape[:2])); o['飘带'+n]=(G.reshape(-1,3),F if s<0 else F[:,::-1])
        G=under(s,surf); F=grid_faces(np.arange(G.shape[0]*G.shape[1]).reshape(G.shape[:2])); o['领下带'+n]=(G.reshape(-1,3),F if s<0 else F[:,::-1])
    return o
