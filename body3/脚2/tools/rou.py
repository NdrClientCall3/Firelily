# 从骨架往外包肉：脚身 = 一圈圈剖面放样（踝口→绕过跟→前脚掌），每根趾 = 沿骨头的放样；再柔和相融，底面压在地上
import numpy as np, vtk
from scipy.interpolate import PchipInterpolator as Pc, CubicSpline as Cs, Akima1DInterpolator as Ak
from scipy.ndimage import map_coordinates
from vk import pd,norm
from vtk.util.numpy_support import vtk_to_numpy,numpy_to_vtk
def sp(x,n): return np.sign(x)*np.abs(x)**(2/n)
# ---------- 参数 ----------
# 每圈：T=(u,z) 脚背/小腿前点  B=(u,z) 跟腱/跟/脚底点  sT sB 这两点的左右位置  内缘 sm 高度比 qm  外缘 sl 高度比 ql  圆度 内上 内下 外上 外下
RING=np.array([
# uT   zT    uB   zB    sT   sB    sm    qm   sl   ql   nmt  nmb  nlt  nlb
[ 70, 125,  15, 125,   0,   0,  -23.5,.57, 23.5,.55, 2.1, 1.95,2.1, 1.95],
[ 71, 100,  13.2,100,  0,   0,  -23.5,.57, 23.5,.54, 2.1, 1.92,2.1, 1.92],
[ 73.5,87,  13,  81,   0,   0,  -23.5,.56, 23.5,.52, 2.1, 1.78,2.1, 1.78],
[ 79,  76, 10.6, 62,  -.5,  .3, -24,  .55, 24,  .50, 2.05,1.72,2.1, 1.72],
[ 86,  68,  4.6, 43,  -1,   1,  -24.2,.54, 23.6,  .45, 2.0, 1.8, 2.05,1.8],
[ 94,  61.5,.6,  22,  -2,   2,  -25.5,.53, 26,  .38, 1.95,2.1, 1.95,2.2],
[103,  56,   8,  2.5, -3,   2.5,-25.8,.53, 28.5,.32, 1.9, 2.2, 1.85,2.3],
[112,  51.5,32, -.7, -4,   4,  -25.9,.53, 31,  .28, 1.85,2.0, 1.75,2.3],
[122,  46.3,64,  2.2, -5,  10,  -26.9,.51, 33.5,.25, 1.85,1.75,1.7, 2.3],
[133,  40.6,100, 2.6, -6,  13,  -29.4,.48, 36.8,.25, 1.85,1.7, 1.65,2.3],
[144,  35,  126, 1.7, -7,   8,  -32.1,.43, 39.5,.28, 1.9, 2.0, 1.7, 2.2],
[153,  30.5,148, 1.0,  -8,   3,  -32.2,.42, 40.6,.34, 2.05,2.2, 1.85,2.15],
[161,  26,  163, .6, -8,   3,  -31.3,.45, 38.5,.40, 2.15,2.2, 2.0, 2.1],
[167,  21.5,169, 3.4, -7,   3,  -28,  .5,  34,  .45, 2.1, 2.1, 2.0, 2.0],
])
# 每趾：中线平面点 (u,s)；轮廓控制 k=(沿长 0..1): 上缘z 下缘z 半宽
TOE=dict(
大=dict(c=[(146,-18.0),(164,-19.6),(182,-19.4),(208,-15.6)], k=[0,.10,.27,.35,.42,.48,.54,.63,.72,.82,.91,1],
  top=[19,26.2,25.4,23.8,22.1,20.7,19.5,17.9,16.7,16.3,16.6,16.7], bot=[9,6.5,4.0,4.0,3.4,1.4,-.4,-.9,-.9,-.8,-.6,-.4], w=[6,10.4,10.6,10.1,9.9,10.2,11.0,12.1,12.4,11.7,10.1,8.2], R=8.8, Rt=4.2, Rb=12.5, zc=[.46,.46,.46,.46,.46,.46,.46,.47,.48,.51,.58,.67], n=2.06, roll=0, et=2.2, eb=1.5),
二=dict(c=[(152,-.4),(168,.3),(184,1.5),(203,1.7)], k=[0,.10,.24,.36,.47,.56,.65,.73,.80,.88,.95,1], top=[16.5,21.8,22.9,22.8,22.4,21.8,19.7,16.9,14.7,12.8,10.8,9.2], bot=[12,9.5,8.2,8.4,8.5,7.6,5.8,3.0,.6,-.8,-.4,1.0], w=[4,6.9,6.8,6.7,6.9,6.8,6.4,6.4,7.0,7.4,6.7,5.3], R=5.6, zc=[.45,.45,.45,.45,.45,.45,.45,.45,.46,.48,.52,.55], n=2.1, roll=0, et=1.8, eb=1.9, Rt=5.0, Rb=5.6),
三=dict(c=[(147,11),(162,12.6),(178,15.0),(195,14.0)], k=[0,.10,.24,.36,.47,.56,.65,.73,.80,.88,.95,1], top=[15.2,20.6,21.6,21.5,21.1,20.6,18.6,15.9,13.9,12.2,10.4,8.8], bot=[11,9.0,7.8,7.9,8.0,7.1,5.4,2.8,.6,-.8,-.4,1.0], w=[4,6.7,6.6,6.45,6.6,6.5,6.1,6.1,6.7,7.1,6.4,5.1], R=5.3, zc=[.45,.45,.45,.45,.45,.45,.45,.45,.46,.48,.52,.55], n=2.1, roll=5, et=1.8, eb=1.9, Rt=5.0, Rb=5.6),
四=dict(c=[(140,21.3),(154,24.6),(169,27.6),(186.3,25.2)], k=[0,.10,.24,.36,.47,.56,.65,.73,.80,.88,.95,1], top=[13.7,18.8,19.6,19.5,19.2,18.8,17.0,14.6,12.8,11.3,9.7,8.3], bot=[10,8.4,7.2,7.2,7.2,6.4,4.8,2.5,.5,-.8,-.4,1.0], w=[4,6.5,6.35,6.2,6.35,6.25,5.85,5.85,6.45,6.8,6.15,4.9], R=5.1, zc=[.45,.45,.45,.45,.45,.45,.45,.45,.46,.48,.52,.55], n=2.1, roll=13, et=1.8, eb=1.9, Rt=5.0, Rb=5.6),
小=dict(c=[(127,30.4),(142,35.4),(157,39.3),(173.3,35.2)], k=[0,.10,.24,.36,.47,.56,.65,.73,.80,.88,.95,1], top=[12.4,16.7,17.3,17.1,16.7,16.3,14.7,12.8,11.3,10.1,8.8,7.6], bot=[9,7.4,6.2,6.1,6.1,5.4,4.0,2.1,.4,-.8,-.4,.9], w=[4,6.7,6.5,6.35,6.4,6.25,5.85,5.85,6.35,6.7,6.0,4.8], R=5.0, zc=[.45,.45,.45,.45,.45,.45,.45,.45,.46,.48,.52,.55], n=2.1, roll=24, et=1.8, eb=1.9, Rt=5.0, Rb=5.6),
)
K_TOE=11.0; K_BETW=.8; K_FLOOR=3.6
# 加减的软块：(u,s,z) 半径(u,s,z) 量 mm（正=鼓）
BUMP=[
# 内踝：圆钝的一颗，下后方一弯浅凹
((51,-23,71),(11.5,9,12),5.0),((38,-24,57),(11,9,9),-1.7),((33,-23,72),(8,9,14),-1.4),
# 外踝：比内踝低、靠后，圆；下面一弯浅凹，前下小肉包
((42,23,62),(10.5,9,12),5.4),((43,25,48),(14,9,8),-1.0),((26,22,68),(10,10,17),-1.4),((60,25,60),(10,9,10),-1.0),((76,22,46),(17,11,12),1.0),
# 跟腱两侧、跟球
((23,-17,84),(9,9,18),-2.6),((21,17,82),(9,9,18),-2.4),((16,-22,17),(17,9,13),1.5),((17,23,16),(17,9,13),1.5),((22,1,0),(20,17,9),1.2),
# 足弓、第五跖骨底
((92,-24,12),(30,17,15),-5.5),((84,30,12),(14,9,9),1.2),
# 趾缝往脚背里延伸的浅沟：远处浅、近处深（二三、三四、四五之间）；脚背前沿提前放平
((171,8.6,19),(9,3,9),-2.3),((160,7.6,24),(13,3.6,9),-1.6),((166,20.5,17),(9,3,9),-2.3),((155,18.6,22),(13,3.6,9),-1.6),((156,32.2,14),(9,3,8),-2.1),((145,29,19),(13,3.6,9),-1.5),
((158,14,25),(10,20,8),-.5),
# 前掌肉垫：大趾根一大块、小趾根、中间；之间一道浅谷
((150,-19,0),(17,12,9),3.6),((136,26,0),(18,12,9),3.2),((151,6,0),(12,11,8),2.8),((143,-6,1),(16,5.5,8),-1.6),
]
def shear(X):
    """前脚掌随跖骨头的斜线往后退：外侧多，内侧少"""
    u,s=X[:,0],X[:,1]; w=np.clip((u-62)/112,0,1); w=w*w*w*(w*(6*w-15)+10); d=np.where(s>0,-19*(np.abs(s)/34)**1.6,-4.5*(np.abs(np.minimum(s+4,0))/28)**2); X=X.copy(); X[:,0]+=w*d; return X
# ---------- 放样 ----------
def closed(P,nr,nc):
    """一圈圈点 + 两头封 -> 三角面"""
    F=[]
    for i in range(nr-1):
        for j in range(nc):
            a,b,c,d=i*nc+j,i*nc+(j+1)%nc,(i+1)*nc+(j+1)%nc,(i+1)*nc+j; F+=[(a,b,c),(a,c,d)]
    A=P.reshape(nr,nc,3); m=len(P); P=np.r_[P,A[0].mean(0)[None],A[-1].mean(0)[None]]
    for j in range(nc): F+=[(m,(j+1)%nc,j),(m+1,(nr-1)*nc+j,(nr-1)*nc+(j+1)%nc)]
    return P,np.array(F)
def body_pts(ring,nr=130,nc=96):
    mid=np.c_[(ring[:,0]+ring[:,2])/2,(ring[:,1]+ring[:,3])/2]; h=np.r_[0,np.cumsum(np.hypot(*(np.diff(ring[:,:2],axis=0).T))+.45*np.hypot(*(np.diff(ring[:,2:4],axis=0).T)))]
    x=np.linspace(0,h[-1],nr); R=np.c_[Cs(h,ring[:,:8])(x),Pc(h,ring[:,8:])(x)] if 0 else Ak(h,ring)(x)
    th=np.linspace(0,np.pi/2,nc//4+1)[:-1]; P=[]
    for r in R:
        uT,zT,uB,zB,sT,sB,sm,qm,sl,ql,a,b,c,d=r; S=[];Q=[]
        C,Z=np.cos(th),np.sin(th)
        S+=[sB+(sl-sB)*sp(Z,d)];Q+=[ql*(1-sp(C,d))]                     # 底 -> 外缘
        S+=[sT+(sl-sT)*sp(C,c)];Q+=[ql+(1-ql)*sp(Z,c)]                  # 外缘 -> 顶
        S+=[sT+(sm-sT)*sp(Z,a)];Q+=[qm+(1-qm)*sp(C,a)]                  # 顶 -> 内缘
        S+=[sB+(sm-sB)*sp(C,b)];Q+=[qm*(1-sp(Z,b))]                     # 内缘 -> 底
        S=np.concatenate(S);Q=np.concatenate(Q); P.append(np.c_[uB+(uT-uB)*Q,S,zB+(zT-zB)*Q])
    return np.concatenate(P),nr,len(P[0])
def toe_pts(t,nr=70,nc=40):
    c=np.array(t['c'],float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(c,axis=0).T))]; Ln=d[-1]; f=Cs(d,c)
    R=t['R']; a=np.linspace(0,Ln-R,nr*3//5,endpoint=False); b=Ln-R+R*np.sin(np.linspace(0,np.pi/2,nr-len(a)+1)[:-1]); x=np.r_[a,b]
    k=x/Ln; top,bot,w=[Ak(t['k'],t[q])(k) for q in('top','bot','w')]; xe=np.clip((x-(Ln-R))/R,0,1); cl=lambda p,q:np.clip(1-np.clip((x-(Ln-q))/q,0,1)**p,0,1)**(1/p); et,eb=cl(t['et'],t.get('Rt',R)),cl(t['eb'],t.get('Rb',R)); e=cl(2.05,R)
    zc=bot+(top-bot)*(Ak(t['k'],t['zc'])(k) if np.ndim(t['zc']) else t['zc']); th=np.linspace(0,2*np.pi,nc,endpoint=False); P=[]
    for i in range(len(x)):
        p=f(x[i]); g=f(x[i],1); g/=np.hypot(*g); lat=np.array([-g[1],g[0]]); n=t['n']; cs,sn=np.cos(th),np.sin(th); E=e[i]
        s=w[i]*sp(cs,n)*E; z=np.where(sn>0,zc[i]+(top[i]-zc[i])*sp(sn,n)*et[i],zc[i]+(zc[i]-bot[i])*sp(sn,n)*eb[i])
        q=np.clip((k[i]-.35)/.35,0,1); ro=np.radians(t['roll'])*q*q*(3-2*q); z0=zc[i]; s,z=s*np.cos(ro)+(z-z0)*np.sin(ro),z0-s*np.sin(ro)+(z-z0)*np.cos(ro)
        P.append(np.c_[p[0]+lat[0]*s,p[1]+lat[1]*s,z])
    return np.concatenate(P),len(x),nc
class Field:
    """放样体的有符号距离，存在格子上，三次插值取值"""
    def __init__(s,P,F,h,pad):
        q=vtk.vtkImplicitPolyDataDistance(); m=norm(pd(P,F)); q.SetInput(m); s.lo=P.min(0)-pad; s.h=h; n=np.ceil((P.max(0)+pad-s.lo)/h).astype(int)+1
        g=np.stack(np.meshgrid(*[s.lo[i]+h*np.arange(n[i]) for i in range(3)],indexing='ij'),-1).reshape(-1,3); o=vtk.vtkDoubleArray(); q.FunctionValue(numpy_to_vtk(np.ascontiguousarray(g),deep=1),o); s.g=vtk_to_numpy(o).reshape(n).copy(); s.n=n
        from scipy.ndimage import spline_filter; s.c=spline_filter(s.g,3)
    def __call__(s,X):
        t=((X-s.lo)/s.h).T; q=np.clip(t,0,(s.n-1)[:,None]); v=map_coordinates(s.c,q,order=3,prefilter=False,mode='nearest'); return v+np.linalg.norm((t-q),axis=0)*s.h
def smin(a,b,k):
    h=np.clip(k-np.abs(a-b),0,None)/k; return np.minimum(a,b)-h*h*h*k/6
def smax(a,b,k): return -smin(-a,-b,k)
class Foot:
    def __init__(s,ring=None,toe=None,bump=None,hb=1.4,ht=.7):
        s.bump=BUMP if bump is None else bump; P,a,b=body_pts(RING if ring is None else ring); P=shear(P); s.bP=P; s.body=Field(*closed(P,a,b),hb,8)
        s.toe=[]; 
        for t in (TOE if toe is None else toe).values():
            P,a,b=toe_pts(t); s.toe.append(Field(*closed(P,a,b),ht,7))
    def raw(s,X):
        b=s.body(X)
        for c,r,m in s.bump:
            q=((X-np.array(c))/np.array(r)); b=b-m*np.exp(-(q*q).sum(1)*1.1)
        return s.join(b,[f(X) for f in s.toe],X[:,2])
    def join(s,b,T,z=None):
        t=None
        for v in T: t=v if t is None else smin(t,v,K_BETW)
        return smin(b,t,K_TOE if z is None else np.interp(z,[4,12],[3.0,K_TOE]))
    def part(s,X,mask):
        '''每个点只看自己那根趾（mask: 点×5），相邻的趾互不粘连'''
        b=s.body(X)
        for c,r,m in s.bump: q=((X-np.array(c))/np.array(r)); b=b-m*np.exp(-(q*q).sum(1)*1.1)
        T=[np.where(mask[:,i],f(X),1e3) for i,f in enumerate(s.toe)]; return smax(s.join(b,T,X[:,2]),-X[:,2],K_FLOOR)
    def __call__(s,X): return smax(s.raw(X),-X[:,2],K_FLOOR)
    def mesh(s,h=.9,ztop=100.):
        lo=np.array([-5,-40,-1.5]); hi=np.array([213,48,112]); n=np.ceil((hi-lo)/h).astype(int)+1
        g=np.stack(np.meshgrid(*[lo[i]+h*np.arange(n[i]) for i in range(3)],indexing='ij'),-1).reshape(-1,3); v=np.concatenate([s(c) for c in np.array_split(g,12)])
        v=np.maximum(v,g[:,2]-ztop).reshape(n)
        im=vtk.vtkImageData(); im.SetDimensions(*n); im.SetSpacing(h,h,h); im.SetOrigin(*lo); im.GetPointData().SetScalars(numpy_to_vtk(v.transpose(2,1,0).ravel(),deep=1))
        f=vtk.vtkFlyingEdges3D(); f.SetInputData(im); f.SetValue(0,0); f.ComputeNormalsOff(); f.Update(); o=f.GetOutput()
        P=vtk_to_numpy(o.GetPoints().GetData()).astype(float); F=vtk_to_numpy(o.GetPolys().GetData()).reshape(-1,4)[:,1:]; return P,F
    def grad(s,X,e=.15):
        G=np.stack([s(X+np.eye(3)[i]*e)-s(X-np.eye(3)[i]*e) for i in range(3)],1); return G/(np.linalg.norm(G,axis=1,keepdims=True)+1e-9)
