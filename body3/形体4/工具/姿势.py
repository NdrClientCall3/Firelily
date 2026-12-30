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
 '弯':dict(root=(0,.045,-.008),盆前=20,前倾=17,胸前=13,颈前=2,头=rot(X,-8),臂={'L':((.12,-.28,-1),(.00,-.40,-1),0),'R':((.12,-.28,-1),(.00,-.40,-1),0)},锁L=5,锁R=5),
 '坐':dict(root=(0,.349,-.364),盆前=4,前倾=-3,胸前=1,颈前=0,头=rot(X,3),踝L=(-.016,-.010,0),踝R=(.016,-.010,0),膝向L=-2,膝向R=-2,臂={'L':((.17,-.17,-1),(-.16,-1,-.42),45),'R':((.17,-.17,-1),(-.16,-1,-.42),45)},锁L=5,锁R=5),
 '1':dict(root=(0,.002,-.001),臂={'L':((.20,.06,-1),(.055,-.16,-1),0),'R':((.20,.06,-1),(.055,-.16,-1),0)},锁L=5,锁R=5,头=rot(X,2)),
 '2':dict(root=(.030,.004,-.004),盆=-5.5,盆转=5,腰=4.0,胸=4.0,胸转=-6,颈=-1.5,头=rot(Y,-3)@rot(Z,-6)@rot(X,3),踝L=(-.018,.006,0),踝R=(-.030,-.045,.003),足R=(0,0,-14),足L=(0,0,3),膝向R=12,膝向L=4,臂={'L':((.13,.07,-1),(.02,-.20,-1),0),'R':((.26,.04,-1),(.10,-.20,-1),0)},锁L=5,锁R=5),
 '3':dict(root=(-.028,.004,-.004),盆=5,盆转=-7,腰=-3.5,胸=-3.5,胸转=7,颈=1.5,头=rot(Y,5)@rot(Z,10)@rot(X,5),踝R=(.016,.004,0),踝L=(.012,.040,.004),足L=(0,0,12),足R=(0,0,-2),膝向L=2,膝向R=4,臂={'L':((.17,.09,-1),(-.16,-.36,-.95),12),'R':((.18,.10,-1),(.03,-.17,-1),0)},锁L=5,锁R=5)}
def get(n): return build(**姿[n])

def slerp(R,k):
    c=np.clip((np.trace(R)-1)/2,-1,1); a=np.arccos(c)
    if a<1e-6: return np.eye(3)
    v=np.array([R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1]]); return rot(v,np.degrees(a)*k)
def part(n,k):
    """姿势的 k 分之几（每根骨各自按角度插）"""
    p,root=get(n); return {b:slerp(np.asarray(R),k) for b,R in p.items()},tuple(np.array(root)*k)

import 坐姿规则 as 坐
凳深,凳宽,凳前=.345,.38,.135
def 摆(P,W,M):
    """蒙皮 + 髋补。P 全身的点，W 半边权重"""
    Q=G.skin(P,W,M); ip,il=G.骨.index('盆'),G.骨.index('腿L'); near=(P[:,2]>.55)&(P[:,2]<1.0)&(W[:,il]+W[:,ip]>1e-4)
    for s,m in(('L',P[:,0]>=-1e-6),('R',P[:,0]<-1e-6)):
        i=np.nonzero(m&near)[0]; H=(M['盆']@np.r_[J('髋',s),1])[:3]; Q[i]=坐.髋补(Q[i],P[i],W[i,il],W[i,ip],H,M['盆'][:3,:3],M['腿'+s][:3,:3])
    for s,m in(('L',P[:,0]>1e-6),('R',P[:,0]<-1e-6)):
        for a,b,j,k in(('臂','前','肘',.75),('腿','胫','膝',.35)):
            wa,wb=W[:,G.骨.index(a+'L')],W[:,G.骨.index(b+'L')]; i=np.nonzero(m&(wa>1e-4)&(wb>1e-4))[0]; Q[i]=坐.折补(Q[i],wa[i],wb[i],(M[a+s]@np.r_[J(j,s),1])[:3],M[a+s][:3,:3],M[b+s][:3,:3],k)
    return Q
def 凳面(M): return (M['盆']@np.r_[J('髋','L'),1])[2]-坐.坐高
def 区(P,W): return 坐._s((P[:,2]-.47)/.06)*坐._s((.93-P[:,2])/.06)*(W[:,[G.骨.index(b) for b in('盆','腿L','胫L')]].sum(1))
