# 火莉莉身体的"体块"：胸廓、骨盆、大腿小腿、上臂前臂、三角肌、斜方、锁骨、腋前后襞、颈。单位米，Z 上，脸朝 -Y，只写她的左半边(+X)。
# f(P)<0 在体内。各块用平滑并集揉在一起，关节处自然过渡。改形状就改下面的表。
import numpy as np, 抬
from scipy.interpolate import Akima1DInterpolator as AK, PchipInterpolator as PC
def tab(s): return np.array([[float(v) for v in l.split()] for l in s.strip().splitlines()])
def curve(T):
    T=T[np.argsort(T[:,0])]; z=T[:,0]; g=np.linspace(z[0],z[-1],400); V=np.stack([PC(z,T[:,i])(g) for i in range(1,T.shape[1])],1)
    k=np.exp(-.5*(np.arange(-24,25)/8.)**2); k/=k.sum()        # 把折线感揉掉
    W=np.stack([np.convolve(np.r_[2*V[0,i]-V[1:25,i][::-1],V[:,i],2*V[-1,i]-V[-25:-1,i][::-1]],k,'valid') for i in range(V.shape[1])],1)
    return lambda q:np.stack([np.interp(q,g,W[:,i]) for i in range(W.shape[1])],-1)
# 躯干  z   半宽   前    后    最宽处y  前方圆度 后方圆度（2=椭圆，大=方）
躯干=tab('''
1.250 .025 -.030 .028 -.002 2.0 2.0
1.225 .045 -.042 .039  .000 2.0 2.0
1.195 .070 -.056 .052  .002 2.0 2.1
1.165 .083 -.0735 .0620 .004 2.0 2.15
1.130 .0915 -.0900 .0690 .004 2.05 2.15
1.100 .096 -.0975 .0690 .002 2.1 2.15
1.060 .0965 -.0970 .0620 -.002 2.1 2.15
1.025 .0935 -.0905 .0510 -.006 2.1 2.1
.990 .0895 -.0840 .0415 -.010 2.05 2.1
.960 .0885 -.0815 .0370 -.012 2.05 2.1
.925 .0920 -.0830 .0400 -.012 2.05 2.1
.890 .0975 -.0840 .0480 -.010 2.05 2.1
.850 .1080 -.0800 .0580 -.004 2.05 2.1
.815 .1145 -.0745 .0620  .002 2.05 2.1
.780 .1130 -.066 .0590  .002 2.1 2.1
.745 .0960 -.055 .047 -.003 2.0 2.0
.700 .1000 -.035 .030 -.003 2.0 2.0''')
躯干[:,0]=抬.躯(躯干[:,0])
# 腿  z  外   内   前   后
腿=tab('''
.840 .084 .020 -.062 .048
.800 .1015 .010 -.069 .0560
.760 .1155 .006 -.0740 .0605
.720 .1185 .0065 -.0765 .0570
.680 .1175 .0090 -.0768 .0530
.620 .1150 .0140 -.0748 .0465
.560 .1095 .0205 -.0702 .0365
.500 .1030 .0250 -.0625 .0262
.460 .0998 .0243 -.0590 .0195
.430 .0960 .0255 -.0545 .0205
.400 .0992 .0265 -.0485 .0288
.360 .1027 .0244 -.0448 .0395
.325 .1020 .0220 -.0428 .0442
.285 .0987 .0225 -.0396 .0425
.240 .0938 .0279 -.0354 .0364
.190 .0880 .0357 -.0312 .0299
.150 .0845 .0385 -.0285 .0270
.110 .0835 .0390 -.0285 .0285
.080 .0850 .0380 -.0300 .0310''')
# 手臂：关节和沿臂截面  t(0 肩 1 肘 2 腕)  外 内 前 后（离骨线的距离）
肩=np.array([.106,.007,1.166]); 肘=np.array([.195,.013,.951]); 腕=np.array([.290,-.034,.773])
抬肩=np.array([0,0,抬.高]); 肩=肩+抬肩; 肘=肘+抬肩; 腕=腕+抬肩
臂=tab('''
-.10 .034 .032 .035 .034
.15 .0305 .029 .0330 .0315
.35 .0292 .028 .0315 .0300
.60 .0280 .0275 .0305 .0290
.85 .0268 .0268 .0285 .0282
1.0 .0270 .0268 .0278 .0300
1.15 .0290 .0268 .0288 .0288
1.32 .0287 .0264 .0290 .0280
1.55 .0247 .0238 .0262 .0252
1.80 .0182 .0180 .0220 .0212
2.0 .0152 .0148 .0203 .0195
2.1 .0152 .0148 .0203 .0195''')
臂[:,1:]*=np.interp(臂[:,0],[-.1,.15,.6,1,1.15,1.35,1.6,1.85],[1.03,1.08,1.11,1.08,1.11,1.12,1.08,1.0])[:,None]      # 上臂、前臂饱满一点，到腕口不变
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def sect(dx,dy,wx,wy,n):
    n=np.asarray(n); q=(np.abs(dx/wx)**n+np.abs(dy/wy)**n+1e-12)**(1/n); r=np.hypot(dx,dy)
    return (q-1)*np.where(q>1e-3,r/q,np.minimum(wx,wy))          # 沿径向的距离
_T=curve(躯干); _L=curve(腿); _A=curve(臂)
def f_torso(P):
    x,y,z=P.T; w,yf,yb,yc,nf,nb=_T(z).T; dy=y-yc; fr=dy<0; d=sect(x,dy,w,np.where(fr,yc-yf,yb-yc),np.where(fr,nf,nb))
    return np.maximum(d,smaxcap(z))
def smaxcap(z): return np.maximum(z-1.228-抬.高,.735-z)
def f_leg(P):
    x,y,z=P.T; xo,xi,yf,yb=_L(z).T; xc=(xo+xi)/2; yc=(yf+yb)/2-.004*np.clip((z-.45)/.2,0,1); dx=x-xc; dy=y-yc
    d=sect(dx,dy,(xo-xi)/2,np.where(dy<0,yc-yf,yb-yc),2.1); return np.maximum(d,z-.835)
def bez():
    # 骨线：肩→肘→腕，肘处揉圆
    s=np.linspace(.08,2.1,163); C=np.where((s<1)[:,None],肩+(肘-肩)*s[:,None],肘+(腕-肘)*(s[:,None]-1)); k=np.exp(-.5*(np.arange(-20,21)/6.5)**2); k/=k.sum()
    pad=np.r_[C[0]+(C[0]-C[1])*np.arange(20,0,-1)[:,None],C,C[-1]+(C[-1]-C[-2])*np.arange(1,21)[:,None]]
    return s,np.stack([np.convolve(pad[:,i],k,'valid') for i in range(3)],1)
臂t,臂线=bez(); 臂向=np.gradient(臂线,axis=0); 臂向/=np.linalg.norm(臂向,axis=1)[:,None]
def frame(T):
    fr=np.array([0,-1,0.])-T*(-T[...,1:2]); fr/=np.linalg.norm(fr,axis=-1,keepdims=True); ou=np.cross(fr,T); ou=ou*np.sign(ou[...,:1]); return ou,fr
臂外,臂前=frame(臂向)
def arm_param(P):
    a=臂线[:-1]; ab=臂线[1:]-a; u=np.clip(np.einsum('pij,ij->pi',P[:,None]-a[None],ab)/(ab**2).sum(1),0,1); Q=a+u[...,None]*ab; D=((P[:,None]-Q)**2).sum(2); i=D.argmin(1); r=np.arange(len(P)); return i,u[r,i],Q[r,i]
def f_arm(P):
    i,u,Q=arm_param(P); t=臂t[i]+u*(臂t[1]-臂t[0]); ou=臂外[i]*(1-u[:,None])+臂外[i+1]*u[:,None]; fr=臂前[i]*(1-u[:,None])+臂前[i+1]*u[:,None]; T=臂向[i]
    o,n,f,b=_A(t).T; d=P-Q; dx=(d*ou).sum(1); dy=(d*fr).sum(1); ax=(d*T).sum(1); s=sect(dx,dy,np.where(dx>0,o,n),np.where(dy>0,f,b),2.0)
    r=np.hypot(dx,dy); return np.where(np.abs(ax)>1e-6,np.hypot(r,ax)-(r-s),s)
def cap(P,A,R):
    """折线胶囊，半径可变"""
    A=np.asarray(A,float); R=np.asarray(R,float); d=np.full(len(P),9.)
    for a,b,r0,r1 in zip(A,A[1:],R,R[1:]):
        ab=b-a; u=np.clip((P-a)@ab/(ab@ab),0,1); d=np.minimum(d,np.linalg.norm(P-a-u[:,None]*ab,axis=1)-(r0+(r1-r0)*u))
    return d
def ell(P,c,r,ax=None):
    d=P-np.asarray(c); 
    if ax is not None: d=d@np.asarray(ax).T
    r=np.asarray(r); q=np.linalg.norm(d/r,axis=1); g=np.linalg.norm(d/r**2,axis=1)+1e-9; return q*(q-1)/g
def spl(A,R,n=24):
    A=np.asarray(A,float); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(A,axis=0),axis=1))]; g=np.linspace(0,s[-1],n); return AK(s,A)(g),AK(s,np.asarray(R,float))(g)
颈=spl([(0,-.001,1.207),(0,.001,1.240),(0,-.0060,1.264),(0,-.0140,1.284),(0,-.0175,1.310)],[.038,.037,.0355,.0365,.0370])
斜方=spl([(.010,.010,1.238),(.026,.012,1.228),(.050,.013,1.212),(.077,.013,1.1955),(.101,.009,1.179)],[.020,.0185,.0170,.0165,.016])
锁骨=spl([(.012,-.038,1.200),(.040,-.036,1.203),(.070,-.022,1.198),(.099,-.004,1.184)],[.0080,.0078,.0078,.0085])
胸襞=spl([(.066,-.034,1.128),(.092,-.017,1.143),(.115,.000,1.142)],[.014,.016,.016])
背襞=spl([(.066,.024,1.075),(.090,.022,1.100),(.118,.016,1.128)],[.013,.0155,.016])
上背=spl([(.030,.028,1.178),(.058,.029,1.155),(.082,.024,1.140),(.104,.016,1.155)],[.020,.021,.020,.017])
for _q in(斜方,锁骨,胸襞,背襞,上背): _q[0][:,2]=抬.躯(_q[0][:,2])
_ax=臂向[int(np.argmin(abs(臂t-.2)))]; _ou,_fr=frame(_ax[None]); 三角轴=np.stack([_ou[0],_fr[0],_ax])
# 每一笔：x、z 中心，x、z 宽，高（米，正＝鼓），朝向（+1 背面 -1 前面），斜（z 每升 1，x 偏多少）
笔=[
 (.050,1.128,.022,.036,.0050,1,.12),     # 肩胛
 (.000,1.110,.011,.075,-.0040,1,0),      # 脊沟，上段浅
 (.000,.985,.013,.050,-.0050,1,0),       # 脊沟，腰窝最深
 (.030,.985,.014,.045,.0022,1,0),        # 竖脊肌，腰两侧的两条
 (.000,.985,.060,.020,-.0020,-1,0),      # 肋弓下收
 (.052,1.030,.026,.022,.0020,-1,-.5),    # 肋弓边
 (.000,.890,.045,.034,.0020,-1,0),       # 小腹
 (.080,1.160,.020,.024,.0045,-1,0),      # 锁骨外下的窝填平，胸廓到肩头接顺
]
笔=[(a,float(抬.躯(b)),c,d*(1.08 if b>.95 else 1),e,f_,g) for a,b,c,d,e,f_,g in 笔]
臀心,臀径=(.0465,.012,.796),(.054,.0650,.0605)
def 浮雕(P):
    x,y,z=P.T; yc=-.006; u=np.clip((y-yc)/.045,-1,1); sd={1:np.clip(u,0,1)**2*(3-2*np.clip(u,0,1)),-1:np.clip(-u,0,1)**2*(3-2*np.clip(-u,0,1))}; o=np.zeros(len(P))
    for cx,cz,wx,wz,h,s,sl in 笔:
        c=cx+sl*(z-cz); g=np.exp(-.5*((x-c)/wx)**2); g=g+np.exp(-.5*((x+c)/wx)**2) if cx>0 else g; o+=h*g*np.exp(-.5*((z-cz)/wz)**2)*sd[s]
    return o
def f(P):
    P=np.asarray(P,float); M=P*[-1,1,1]
    d=f_torso(P)
    膝盖=smin(ell(P,(.0600,-.0445,.455),(.0165,.0165,.0205)),ell(P,(.0600,-.0375,.418),(.0105,.0130,.0150)),.02)
    L=smin(smin(f_leg(P),膝盖,.014),f_leg(M),.012); d=smin(d,L,.035)
    臀=smin(ell(P,臀心,臀径),ell(M,臀心,臀径),.050); d=smin(d,臀,.030)
    S=smin(cap(P,*斜方),cap(M,*斜方),.03); U=smin(cap(P,*上背),cap(M,*上背),.04)
    d=smin(d,smin(S,U,.04),.045)
    A=smin(f_arm(P),ell(P,(.1085,.007,1.149+抬.高),(.0300,.0355,.054),三角轴),.03)
    F=smin(cap(P,*胸襞),cap(P,*背襞),.03); A=smin(A,F,.035); d=smin(d,A,.042)
    d=smin(d,cap(P,*锁骨),.020)
    d=smin(d,cap(P,*颈),.030)
    return d-浮雕(P)
def grad(P,h=5e-4):
    return np.stack([(f(P+e)-f(P-e))/(2*h) for e in np.eye(3)*h],1)
def proj(P,n=4,mx=.02):
    P=P.copy(); mid=np.abs(P[:,0])<1e-7
    for _ in range(n):
        g=grad(P); g[mid,0]=0; v=f(P); s=(v/np.maximum((g**2).sum(1),.15))[:,None]*g; l=np.linalg.norm(s,axis=1); P-=s*np.minimum(1,mx/np.maximum(l,1e-9))[:,None]
    P[mid,0]=0; return P
