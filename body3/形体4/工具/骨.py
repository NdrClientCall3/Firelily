# 关节位置、每个控制点跟哪根骨、摆姿势（只为检查形体）
import numpy as np, 抬, 坐姿规则 as 坐
try: import 体块 as B
except ImportError: B=None        # Blender 里没有 scipy，用 npz 里存好的
from collections import defaultdict
关节={'盆':(0,.004,.845),'腰':(0,.006,.965),'胸':(0,.032,1.098),'颈':(0,.016,1.256),'头':(0,-.004,1.315),'锁':(.014,-.028,1.196+抬.高),'髋':(.066,-.004,.812),'膝':(.0615,-.020,.447),'踝':(.0615,.006,.078),'趾':(.066,-.088,.016)}
if B: 关节.update(肩=tuple(B.肩),肘=tuple(B.肘),腕=tuple(B.腕))
骨=['盆','腰','胸','颈','头','锁L','臂L','前L','手L','腿L','胫L','足L']
def _s(t): t=np.clip(t,0,1); return t*t*(3-2*t)
def weights(P,F,tag):
    """控制点 → 骨 权重（半边网，+X）。先按位置给种子，再沿网面铺匀"""
    n=len(P); x,y,z=P.T; W=np.zeros((n,len(骨))); ix={b:i for i,b in enumerate(骨)}
    i,u,Q=B.arm_param(P); t=B.臂t[i]+u*(B.臂t[1]-B.臂t[0]); armv=np.isin(tag,(2,3))
    legv=np.isin(tag,(1,4))|((tag==0)&(z<.80))
    a=np.where(armv,1.,0.); fixa=armv&(t>.42)|(tag==5)|(tag==1)|(tag==4)|((tag==0)&((x<.075)|(z<1.07))); a[~fixa]=.5
    l=np.where(legv,1.,0.); fixl=(z<.66)|(z>.90)|(tag>=2)&(tag!=4)|((tag==0)&(x<.004)); l=np.where(z<.66,1.,0.); l=np.where(armv|(tag==5),0,l); l[~fixl]=.5; l[(x<.004)&(z<.8)&(z>.70)]=.5
    nb=defaultdict(set); [ (nb[p].add(q),nb[q].add(p)) for f in F for p,q in zip(f,np.roll(f,-1)) ]
    I=np.concatenate([np.full(len(nb[v]),v) for v in range(n)]); J=np.concatenate([list(nb[v]) for v in range(n)]); c=np.bincount(I,minlength=n)
    for _ in range(300):
        for q,fx in((a,fixa),): m=np.bincount(I,q[J],n)/c; q[~fx]=m[~fx]
    lz=np.where(z<.66,1.,np.where((z<.95)&~armv,坐.腿权重(P),0.)); l=np.where(armv|(tag==5),0,lz); l[(x<.004)&(z<.80)&(z>.60)]=0
    lo=_s((z-.90)/.13); hi=_s((z-1.045)/.11); nk=_s((z-1.230-.25*y)/.045); hd=_s((z-1.274-.55*(y+.02))/.048)
    T=np.stack([1-lo,lo*(1-hi),hi*(1-nk),nk*(1-hd),hd],1); T[tag==5,:]=T[tag==5,:]
    e=_s((t-.86)/.28); h=np.where(tag==3,1,_s((t-1.90)/.14)); cl=_s((x-.03)/.075)*_s((z-1.115)/.08)*(tag!=5)*(1-nk)
    W[:,:5]=T*(1-a-l*(1-a))[:,None]; W[:,ix['锁L']]=W[:,2]*cl; W[:,2]*=1-cl
    W[:,ix['臂L']]=a*(1-e); W[:,ix['前L']]=a*e*(1-h); W[:,ix['手L']]=a*e*h
    k=_s((.447+.045-z+.25*(y+.02))/.09); f=np.where(tag==4,_s((.115-z)/.05),0); W[:,ix['腿L']]=l*(1-a)*(1-k); W[:,ix['胫L']]=l*(1-a)*k*(1-f); W[:,ix['足L']]=l*(1-a)*k*f
    return W/W.sum(1)[:,None], np.where(armv|((tag==0)&(a>.5)),t,-1.)
def rot(ax,deg):
    a=np.radians(deg); u=np.asarray(ax,float); u/=np.linalg.norm(u); K=np.array([[0,-u[2],u[1]],[u[2],0,-u[0]],[-u[1],u[0],0]]); return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
父={'腰':'盆','胸':'腰','颈':'胸','头':'颈','锁':'胸','臂':'锁','前':'臂','手':'前','腿':'盆','胫':'腿','足':'胫'}
轴心={'盆':'盆','腰':'腰','胸':'胸','颈':'颈','头':'头','锁':'锁','臂':'肩','前':'肘','手':'腕','腿':'髋','胫':'膝','足':'踝'}
def mats(pose,root=(0,0,0)):
    """pose: {骨名: 3x3 世界轴下的转动}；左右骨带 L/R。返回每根骨的 4x4"""
    M={}
    def go(b):
        if b in M: return M[b]
        s=b[-1] if b[-1] in 'LR' else ''; k=b.rstrip('LR'); c=np.array(关节[轴心[k]])*([-1,1,1] if s=='R' else [1,1,1]); R=pose.get(b,np.eye(3)); X=np.eye(4); X[:3,:3]=R; X[:3,3]=c-R@c
        if k=='盆': X[:3,3]+=root
        else: p=父[k]; p=p+s if p in('锁','臂','前','腿','胫') else p; X=go(p)@X
        M[b]=X; return X
    for b in 骨: go(b); 
    for b in 骨:
        if b[-1]=='L': go(b[:-1]+'R')
    return M
def skin(P,W,M):
    """P 整个身体的点；W 按半边骨的权重，x<0 用右边的骨"""
    O=np.zeros_like(P); r=P[:,0]<-1e-6; H=np.c_[P,np.ones(len(P))]
    for i,b in enumerate(骨):
        w=W[:,i]
        if b[-1]=='L':
            for m,s in((~r,'L'),(r,'R')): O[m]+=w[m,None]*(H[m]@M[b[:-1]+s][:3].T)
        else: O+=w[:,None]*(H@M[b][:3].T)
    return O
