# 头发外壳：各高度的截面（半宽 a、前 yf、后 yb）-> 从中分线往外往下的母线。坐标=Blender 世界米
import numpy as np
from scipy.interpolate import PchipInterpolator as PC
# z,     a,     yf,    yb      （参考四视图的轮廓量得，下段按原图放宽、不往里兜）
T=np.array([
[1.6165,.000,-.010,.010],
[1.613,.034, .036, .026],
[1.604,.062, .073, .052],
[1.591,.084, .100, .076],
[1.578,.100, .118, .0915],
[1.565,.1118,.131, .1027],
[1.551,.1215,.141, .1122],
[1.538,.1285,.149, .1195],
[1.525,.1345,.155, .1252],
[1.512,.1397,.160, .130 ],
[1.499,.144, .1625,.1332],
[1.472,.1505,.1635,.1378],
[1.446,.1555,.160, .1412],
[1.42, .1605,.155, .1445],
[1.393,.165, .149, .1475],
[1.367,.167, .143, .148 ],
[1.341,.165, .136, .1455],
[1.314,.153,.1275,.132],
[1.288,.140, .118, .1195],
[1.262,.127, .107, .106 ],
[1.236,.115, .096, .093 ]])
_z=T[::-1,0]; fa,ff,fb=[PC(_z,T[::-1,i]) for i in (1,2,3)]
NF,NB=1.95,2.6
# 下垂（第七轮）：无风、只受重力。太阳穴到眉最宽，眼以下不再变宽，耳垂起往脖子收。用户说原图可能有风，所以两侧宽度不再照原图
#  z,   半宽,   后
#  额头以上是一个圆顺的拱（超椭圆），额头以下照表
_f=lambda z:np.maximum(0,1-np.clip((z-1.440)/.1716,0,1)**2.15)**(1/2.15)             # 1.440 高处最宽，1.6116 收成顶（比第六轮低 5 毫米）
_t=np.array([1.6115,1.6105,1.6085,1.606,1.602,1.598,1.591,1.578,1.565,1.551,1.538,1.525,1.512,1.499,1.472])
D=np.vstack([np.stack([_t,.1430*_f(_t),.0110+.1235*_f(_t)],1),np.array([
[1.446,.1430,.1345],[1.42 ,.1430,.1345],[1.393,.1420,.1325],[1.367,.1390,.1280],
[1.341,.1335,.1205],[1.314,.1240,.1100],[1.288,.1130,.0985],[1.262,.1040,.0885],[1.236,.0970,.0800]])]); D[0,1]=0
NB2=2.3; W0,W1=55,80                                     # 展开角 W0 以前（刘海）用老表，W1 以后全用新表，鬓发在中间
# 老表那一半的头顶也降 5 毫米，到头带的高度降为 0
DROP=lambda z:.005*(lambda t:t*t*(3-2*t))(np.clip((z-1.570)/.034,0,1))
da,db=[PC(D[::-1,0],D[::-1,i]) for i in (1,2)]
YR=PC([0,40,60,75,90,110,130,155,180],[-.072,-.075,-.080,-.060,-.022,.006,.022,.037,.043])
def yr(phi): return YR(np.abs(phi))
def section_r(phi,z,y0):
    """从 (0,y0) 水平朝 phi 方向射线到截面的距离；phi 0=前(-Y) 90=她左(+X) 180=后"""
    zn=np.minimum(z,1.6114); out=z+DROP(z)>1.6164; z=np.minimum(z+DROP(z),1.6164); q=np.abs((np.asarray(phi,float)+180)%360-180); w=np.clip((q-W0)/(W1-W0),0,1); w=w*w*(3-2*w)
    def ray(a,yf,yb,nb):
        a=np.maximum(a,1e-5); dx=np.sin(np.radians(phi)); dy=-np.cos(np.radians(phi)); lo=np.zeros(np.broadcast(phi,z).shape); hi=lo+.3
        ins=lambda r: _in(r*dx,y0+r*dy,a,yf,yb,nb); ok=ins(lo)
        for _ in range(34):
            m=(lo+hi)/2; k=ins(m); lo=np.where(k,m,lo); hi=np.where(k,hi,m)
        return np.where(ok,lo,0.)
    k=np.clip((1.525-zn)/.08,0,1); r0=ray(fa(z),ff(z),fb(z),NB); r1=ray(da(zn),ff(z),db(zn),NB+(NB2-NB)*k*k*(3-2*k)); return np.where(out,0.,r0*(1-w)+r1*w)
def _in(x,y,a,yf,yb,nb=2.6):
    # 前后两半各一个超椭圆，中心在最宽处 y=c
    c=(yb-yf)*.5+.004; b=np.where(y<c,c+yf,yb-c); b=np.maximum(b,1e-5)
    n=np.where(y<c,NF,nb); return np.abs(x/a)**n+np.abs((y-c)/b)**n<=1
ZS=np.concatenate([1.6164-np.linspace(0,1,40)**2*.03,np.linspace(1.585,1.236,60)])
class Gen:
    """母线表：phi 网格 × 弧长"""
    def __init__(s,n=361,m=140):
        s.ph=np.linspace(-180,180,n); PH=s.ph[:,None]; y0=yr(PH); r=section_r(PH,ZS[None],y0)
        x=r*np.sin(np.radians(PH)); y=y0-r*np.cos(np.radians(PH)); z=np.broadcast_to(ZS[None],r.shape).copy()
        s.s=np.linspace(0,1.16,m); G=np.zeros((n,m,3)); s.L=np.zeros(n)
        for i in range(n):
            k=np.where(r[i]>1e-6)[0]; j=k[0] if len(k) else 0
            # 顶点高度：半径由 0 起
            ztop=ZS[j]+(0 if j==0 else 0)
            p=np.stack([x[i,j:],y[i,j:],z[i,j:]],1); p=np.vstack([[0,float(y0[i,0]),min(1.6165,ztop+.0006)],p])
            d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; Lc=np.interp(-1.295,-p[:,2],d); s.L[i]=Lc
            for c in range(3): G[i,:,c]=np.interp(s.s*Lc,d,p[:,c])
        from scipy.ndimage import gaussian_filter1d as g1
        s.G=G
        du=np.gradient(np.concatenate([G[-3:-1],G,G[1:3]]),axis=0)[2:-2]; dv=np.gradient(G,axis=1); nn=np.cross(dv,du); 
        nn/=np.maximum(np.linalg.norm(nn,axis=-1,keepdims=True),1e-9); nn[:,0]=nn[:,3]; nn[:,1]=nn[:,3]; nn[:,2]=nn[:,3]; s.N=nn
        c=np.array([0,0,1.45]); 
        if ((G-c)*nn).sum(-1)[:,30:].mean()<0: s.N=-nn
    def at(s,A,phi,t):
        phi=(np.asarray(phi,float)+180)%360-180; f=np.interp(phi,s.ph,np.arange(len(s.ph))); g=np.interp(t,s.s,np.arange(len(s.s)))
        i=np.minimum(f.astype(int),len(s.ph)-2); j=np.minimum(g.astype(int),len(s.s)-2); u=(f-i)[...,None]; v=(g-j)[...,None]
        return A[i,j]*(1-u)*(1-v)+A[i+1,j]*u*(1-v)+A[i,j+1]*(1-u)*v+A[i+1,j+1]*u*v
    def p(s,phi,t): return s.at(s.G,phi,t)
    def n(s,phi,t): q=s.at(s.N,phi,t); return q/np.linalg.norm(q,axis=-1,keepdims=True)
    def z2s(s,phi,z):
        i=int(round((phi+180))); return float(np.interp(-z,-s.G[i,:,2],s.s))
