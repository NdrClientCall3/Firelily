# 几个检查用站姿。角度都是世界轴；腿用两段骨自动够到脚的位置
import numpy as np, 骨 as G
from 骨 import rot
Y,X,Z=(0,1,0),(1,0,0),(0,0,1)
def al(a,b):
    a=np.asarray(a,float)/np.linalg.norm(a); b=np.asarray(b,float)/np.linalg.norm(b); v=np.cross(a,b); c=a@b; K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K/(1+c)
def J(n,s): p=np.array(G.关节[n],float); return p*([-1,1,1] if s=='R' else [1,1,1])
def build(root=(0,0,0),盆=0,腰=0,胸=0,颈=0,头=np.eye(3),盆转=0,胸转=0,足L=(0,0,0),足R=(0,0,0),踝L=(0,0,0),踝R=(0,0,0),膝向L=0,膝向R=0,臂={},抬跟R=0,抬跟L=0,锁L=0,锁R=0,前倾=0,盆前=0,胸前=0,颈前=0):
    p={}; p['盆']=rot(Z,盆转)@rot(Y,盆)@rot(X,盆前); p['腰']=rot(Y,腰)@rot(X,前倾); p['胸']=rot(Z,胸转)@rot(Y,胸)@rot(X,胸前); p['颈']=rot(Y,颈)@rot(X,颈前); p['头']=头; p['锁L']=rot(Y,锁L); p['锁R']=rot(Y,-锁R)
    M=G.mats(p,root)
    for s,off,yaw,kd,hl in(('L',踝L,足L,膝向L,抬跟L),('R',踝R,足R,膝向R,抬跟R)):
        H=(M['盆']@np.r_[J('髋',s),1])[:3]; A=J('踝',s)+off; h,k,a=J('髋',s),J('膝',s),J('踝',s); l1,l2=np.linalg.norm(k-h),np.linalg.norm(a-k); D=A-H; d=np.linalg.norm(D); mx=(l1+l2)*.99985
        if d>mx: H0=H; d=mx
        u=D/np.linalg.norm(D); c=np.clip((l1*l1+d*d-l2*l2)/(2*l1*d),-1,1); f=np.array([np.sin(np.radians(kd))*(1 if s=='L' else -1),-1,0]); f-=u*(f@u); f/=np.linalg.norm(f); K=H+u*l1*c+f*l1*np.sqrt(1-c*c)
        tw=rot(Z,kd*(1 if s=='L' else -1)); R1=al(k-h,K-H); R2=al(a-k,H+u*d-K); R3=rot(Z,yaw[2])@rot(X,-hl); Rp=M['盆'][:3,:3]; p['腿'+s]=Rp.T@R1; p['胫'+s]=R1.T@R2; p['足'+s]=R2.T@R3
    M=G.mats(p,root)
    for s in 'LR':
        if s not in 臂: continue
        up,fo,tw=臂[s]; m=np.array([-1,1,1]) if s=='R' else np.ones(3); up=np.array(up)*m; fo=np.array(fo)*m; sh,el,wr=J('肩',s),J('肘',s),J('腕',s); sg=-1 if s=='R' else 1
        Rp=M['锁'+s][:3,:3]; R1=al(el-sh,up)@rot(el-sh,sg*tw*.4); R2=al(wr-el,fo)@rot(wr-el,sg*tw); p['臂'+s]=Rp.T@R1; p['前'+s]=R1.T@R2; p['手'+s]=np.eye(3)
    return p,root
# 1 安静站着  2 重心在她左腿，右脚松开半步  3 重心在右腿，头微侧，手在身前
H=(.20,.05,-1); 
姿={
 '弯':dict(root=(0,.045,-.008),盆前=20,前倾=17,胸前=13,颈前=2,头=rot(X,-8),臂={'L':((.12,-.28,-1),(.00,-.40,-1),0),'R':((.12,-.28,-1),(.00,-.40,-1),0)},锁L=1,锁R=1),
 '坐':dict(root=(0,.330,-.358),盆前=-8,前倾=5,胸前=5,颈前=-1,头=rot(X,3),踝L=(-.016,-.010,0),踝R=(.016,-.010,0),膝向L=-2,膝向R=-2,臂={'L':((.16,-.16,-1),(-.10,-1,-.42),0),'R':((.16,-.16,-1),(-.10,-1,-.42),0)},锁L=1,锁R=1),
 '1':dict(root=(0,.002,-.001),臂={'L':((.20,.06,-1),(.055,-.16,-1),0),'R':((.20,.06,-1),(.055,-.16,-1),0)},锁L=2,锁R=2,头=rot(X,2)),
 '2':dict(root=(.030,.004,-.004),盆=-5.5,盆转=5,腰=4.0,胸=4.0,胸转=-6,颈=-1.5,头=rot(Y,-3)@rot(Z,-6)@rot(X,3),踝L=(-.018,.006,0),踝R=(-.030,-.045,.003),足R=(0,0,-14),足L=(0,0,3),膝向R=12,膝向L=4,臂={'L':((.13,.07,-1),(.02,-.20,-1),0),'R':((.26,.04,-1),(.10,-.20,-1),0)},锁L=2,锁R=3),
 '3':dict(root=(-.028,.004,-.004),盆=5,盆转=-7,腰=-3.5,胸=-3.5,胸转=7,颈=1.5,头=rot(Y,5)@rot(Z,10)@rot(X,5),踝R=(.016,.004,0),踝L=(.012,.040,.004),足L=(0,0,12),足R=(0,0,-2),膝向L=2,膝向R=4,臂={'L':((.17,.09,-1),(-.16,-.36,-.95),12),'R':((.18,.10,-1),(.03,-.17,-1),0)},锁L=2,锁R=2)}
def get(n): return build(**姿[n])

def slerp(R,k):
    c=np.clip((np.trace(R)-1)/2,-1,1); a=np.arccos(c)
    if a<1e-6: return np.eye(3)
    v=np.array([R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1]]); return rot(v,np.degrees(a)*k)
def part(n,k):
    """姿势的 k 分之几（每根骨各自按角度插）"""
    p,root=get(n); return {b:slerp(np.asarray(R),k) for b,R in p.items()},tuple(np.array(root)*k)
