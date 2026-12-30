# 修正形变：在大角度姿势下，用保体积的对偶四元数结果 + 关节处抹柔，反推回静止姿势的位移。键：elL kneL upL hipL（右边镜像）
import numpy as np
from pose import *
X_,Y_,Z_=np.eye(3); _t=np.array([.46,0,-.888])
import json,os
def _rv(M): 
    from scipy.spatial.transform import Rotation as Ro; return Ro.from_matrix(M).as_rotvec(degrees=True)
def _th():
    p=H+'tmp/pose_握拳.json'; x=json.load(open(p,encoding='utf8'))['th'] if os.path.exists(p) else [22,-16,-17,56,37]
    ps={'th1L':[(D,x[0]),(Nn,x[1]),(Wr,x[2])],'th2L':flex('th2L',x[3])}; v=_rv(rot(D,x[0])@rot(Nn,x[1])@rot(Wr,x[2])); return ps,v/np.linalg.norm(v),float(np.linalg.norm(v))
_tp,_ta,_tm=_th(); _ef=np.cross(_t,-Y_); _ef/=np.linalg.norm(_ef)
# 键: 骨, 极限姿势, 保体积比例, 轴（静止时的世界方向）, 起角, 止角
KEYS=dict(elL=('farmL',{'farmL':(_ef,130)},.75,_ef,40,130),kneL=('shinL',{'shinL':(X_,120)},.65,X_,30,120),
 upL=('uarmL',{'clavL':(-Y_,22.5),'uarmL':(-Y_,100.5)},.45,-Y_,40,100),fwL=('uarmL',{'clavL':(-Z_,12),'uarmL':(_ef,85)},.30,_ef,30,85),
 thL=('th1L',_tp,.35,_ta,8,round(_tm,1)))
# 抬腿、坐下：四档形变接力，每档在自己的角度为 1，两边线性退到 0；110 度以后保持
HIP=dict(hipaL=(30,[(0,0),(30,1),(60,0)]),hipbL=(60,[(30,0),(60,1),(90,0)]),hipL=(90,[(60,0),(90,1),(110,0)]),hipcL=(110,[(90,0),(110,1)]))
for k_,(a_,cv_) in HIP.items(): KEYS[k_]=('thighL',{'thighL':(-X_,a_)},0.,-X_,cv_[0][0],cv_[-1][0])
CURVE={k_:[(v_[4],0),(v_[5],1)] for k_,v_ in KEYS.items()}; CURVE.update({k_:v_[1] for k_,v_ in HIP.items()})
def m2q(M):
    w=np.sqrt(max(0,1+M[0,0]+M[1,1]+M[2,2]))/2
    if w>1e-3: return np.array([w,(M[2,1]-M[1,2])/(4*w),(M[0,2]-M[2,0])/(4*w),(M[1,0]-M[0,1])/(4*w)])
    k=np.argmax(np.diag(M)); v=np.sqrt(np.maximum(0,(np.diag(M)+1)/2)); a=np.eye(3)[k]*v[k]; 
    for j in range(3):
        if j!=k: a[j]=M[k,j]/(2*v[k])
    return np.r_[0,a]
def qm(a,b): return np.stack([a[...,0]*b[...,0]-a[...,1]*b[...,1]-a[...,2]*b[...,2]-a[...,3]*b[...,3],a[...,0]*b[...,1]+a[...,1]*b[...,0]+a[...,2]*b[...,3]-a[...,3]*b[...,2],a[...,0]*b[...,2]-a[...,1]*b[...,3]+a[...,2]*b[...,0]+a[...,3]*b[...,1],a[...,0]*b[...,3]+a[...,1]*b[...,2]-a[...,2]*b[...,1]+a[...,3]*b[...,0]],-1)
def dqs(pose):
    M=mats(pose); q=np.array([m2q(m[:3,:3]) for m in M]); q[q[:,0]<0]*=-1; e=.5*qm(np.c_[np.zeros(len(M)),M[:,:3,3]],q); W=R['W']
    r=W@q; d=W@e; n=np.linalg.norm(r,axis=1,keepdims=True); r/=n; d/=n; c=r*[1,-1,-1,-1]; P=np.c_[np.zeros(len(W)),R['P']]
    return qm(qm(r,P),c)[:,1:]+2*qm(d,c)[:,1:]
_nb=None
def nbr():
    global _nb
    if _nb is None:
        from scipy.sparse import coo_matrix; F=R['F']; a=np.r_[F.ravel(),np.roll(F,-1,1).ravel()]; b=np.r_[np.roll(F,-1,1).ravel(),F.ravel()]; n=len(R['P']); A=coo_matrix((np.ones(len(a)),(a,b)),(n,n)).tocsr(); A.data[:]=1; _nb=A.multiply(1/np.maximum(A.sum(1),1)).tocsr()
    return _nb
def seat(L,ang,A):
    '''坐下的短裤：每一圈有前后两个锚点，站着时水平，随髋角转到大腿断面；圈上的点按前后比例挂在两锚点之间，所以厚度不会丢'''
    P0=R['P']; T=L.copy(); SH,SL,GU=R['SHR'],R['SLR'],R['GUS']; J=R['head'][BN.index('thighL')][1:]; t=ang/90.; t1=min(t,1.)
    Fs=[(-.1138,.900),(-.1145,.880),(-.1155,.866),(-.1180,.8590),(-.1230,.8565),(-.1330,.8562),(-.1470,.8560)]              # 坐下 90 度时：小腹 → 腹股沟折 → 大腿上缘
    Bs=[(.0535,.888),(.0700,.842),(.0775,.795),(.0715,.746),(.0455,.7085),(-.0150,.6975),(-.0900,.6968)]                       # 腰后 → 向后弧出 → 圆着落到坐面 → 坐面到大腿下缘
    pol=lambda p:(np.hypot(*(np.array(p)-J)),np.arctan2(p[0]-J[0],-(p[1]-J[1])))                                                  # 以髋关节为心：0 朝下，正朝后
    def move(p0,p1):
        (r0,a0),(r1,a1)=pol(p0),pol(p1); d_=np.angle(np.exp(1j*(a1-a0))); d_=d_ if d_<.35 else d_-2*np.pi; a=a0+d_*t; r_=r0+(r1-r0)*t1*t1*(3-2*t1) if t<1 else r1; return J+r_*np.array([np.sin(a),-np.cos(a)])
    rows=list(SH[4:])+[SL[0],SL[1]]
    for q,rw in enumerate(rows):
        y=P0[rw,1]; yf,yb=y.min(),y.max(); z=np.median(P0[rw,2]) if q<5 else P0[rw[2],2]; F_,B_=move((yf,z),Fs[q]),move((yb,z),Bs[q]); s=(y-yf)/(yb-yf); T[rw,1:]=F_+s[:,None]*(B_-F_); T[rw,0]=P0[rw,0]
    # 裆：两腿之间的布往前撑平，正面看是一片布，底面连成一片
    e=t1*t1*(3-2*t1); r8=SH[8]; put=lambda ids,p,w:T.__setitem__((ids,slice(1,None)),T[ids,1:]*(1-w)+np.array(p)*w); R_=lambda p:J+(lambda v,a:np.array([v[0]*np.cos(a)-v[1]*np.sin(a)*-1*-1,v[0]*np.sin(a)+v[1]*np.cos(a)]))(np.array(p)-J,0)
    k90=(ang-90)*np.pi/180; rt=lambda p:J+np.array([(p[0]-J[0])*np.cos(k90)+(p[1]-J[1])*np.sin(k90),-(p[0]-J[0])*np.sin(k90)+(p[1]-J[1])*np.cos(k90)])   # 其余角度时跟着大腿转
    for q,rw in enumerate(SH[5:]):                              # 后片中间拉平：几列都落在同一条横线上，不留沟
        ref=T[rw[10],1:]*.35+T[rw[11],1:]*.65; w=[.75,1,1,1][q]*e
        for c_ in(11,12,13,14): T[rw[c_],1:]=T[rw[c_],1:]*(1-w)+ref*w
    for ids,p,w in(([r8[0]],(-.142,.846),e),([r8[1]],(-.138,.850),e*.9),([GU[0][0],GU[1][0]],(-.153,.785),e),([GU[0][1],GU[1][1]],(-.128,.6985),e),([GU[0][2],GU[1][2]],(-.045,.6972),e)):
        for i in ids: put(i,rt(p) if ang<90 else rt(p),w)
    g=np.zeros(len(P0)); g[np.unique(SH[5:])]=1; g[SH[4]]=.5; g[SL[0]]=.8; g[SL[1]]=.4; ix_,sg_=R['idx'],R['sg']; rv=np.where(sg_<0)[0]; mm=np.array([-1,1,1.])
    for _ in range(3):
        T[rv]=T[ix_[rv]]*mm; T[:,1:]+=((A@T-T)*(.5*g)[:,None])[:,1:]; T[rv]=T[ix_[rv]]*mm; T[:,1:]-=((A@T-T)*(.42*g)[:,None])[:,1:]
    return np.where((P0[:,0]>-1e-7)[:,None],T,L)
def build():
    D_={}; part=R['part']; F=R['F']; P0=R['P']; n0=len(P0); pin=lambda k:np.unique(F[part==k]); is1=np.zeros(n0,bool); is1[pin(1)]=1; is2=np.zeros(n0,bool); is2[pin(2)]=1; A=nbr(); W=R['W']
    wt=lambda *b:sum(W[:,BN.index(x)] for x in b)
    for k,(bone,pose,beta,ax,a0,a1) in KEYS.items():
        hip=k in HIP
        if hip: pose={'thighL':(-X_,HIP[k][0]),'thighR':(-X_,HIP[k][0])}          # 按两腿一起求，中线各担一半
        L=lbs(pose); sub=[BN.index(bone)]
        for i,p in enumerate(R['parent']):
            if p in sub: sub.append(i)
        w=W[:,sub].sum(1); act=np.clip(4*w*(1-w),0,1); T=L*(1-beta)+(dqs(pose)*beta if beta else 0); left=P0[:,0]>-.02
        if k in('upL','fwL'):                                 # 肩：衣服和袖里的上臂一起抹顺，躯干远处和袖口不动
            sh=wt('clavL','uarmL'); g=np.clip(sh*2.2,0,1)*np.clip((1-wt('uarmL'))*6,0,1)*is1
            for _ in range(3): g=np.maximum(g,(A@g)*.75*is1)
            for _ in range(16): T=T+(A@T-T)*(.5*g)[:,None]
        elif hip: T=seat(L,HIP[k][0],A)
        else:
            g=act.copy()
            for _ in range(2): g=np.maximum(g,A@g*.6)
            for _ in range(6): T=T+(A@T-T)*(.38*g)[:,None]; T=T+(A@T-T)*(-.36*g)[:,None]
            if k=='kneL':
                n=np.zeros((n0,3)); nn=np.cross(T[F[:,2]]-T[F[:,0]],T[F[:,3]]-T[F[:,1]])
                for q in range(4): np.add.at(n,F[:,q],nn)
                n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12; kx,ky=R['head'][BN.index('shinL')][:2]; an=np.arctan2(P0[:,0]-kx,-(P0[:,1]-ky-.004)); lg=np.isin(np.arange(n0),np.unique(F[np.isin(part,(6,7))]))&(P0[:,0]>0); z_=P0[:,2]; Gz=lambda c_,w_:np.exp(-((z_-c_)/w_)**2)
                push=lg*((.0065*Gz(.480,.013)+.0060*Gz(.438,.012)-.0008*Gz(.461,.008))*np.exp(-(np.abs(an)/.62)**4)-.0045*Gz(.452,.020)*np.exp(-((np.abs(an)-np.pi)/.6)**2)+.0020*(Gz(.505,.02)+Gz(.405,.02))*np.exp(-((np.abs(an)-np.pi)/.6)**2)); T=T+n*push[:,None]
            if k=='thL':                                       # 拇指根的肉被挤得鼓起来
                n=np.zeros((n0,3)); nn=np.cross(T[F[:,2]]-T[F[:,0]],T[F[:,3]]-T[F[:,1]])
                for q in range(4): np.add.at(n,F[:,q],nn)
                n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12; loc=(P0-hd[0])@np.stack([D,Wr,Nn],1); b=np.exp(-(((loc[:,0]-.028)/.014)**2+((loc[:,1]-.020)/.012)**2))*(loc[:,2]<-.004)*(P0[:,0]>0); T=T+n*(.0034*b)[:,None]; g=np.maximum(g,b)
        M=np.einsum('vb,bij->vij',W,mats(pose)); E_=T-L; mv=np.linalg.norm(E_,axis=1)>1e-6; d=np.zeros_like(P0); A3=M[mv][:,:3,:3]
        # 折得很深的点矩阵接近奇异，用带阻尼的逆，位移不会爆
        d[mv]=np.linalg.solve(np.einsum('vji,vjk->vik',A3,A3)+np.eye(3)*.02,np.einsum('vji,vj->vi',A3,E_[mv])[...,None])[...,0]
        l=np.linalg.norm(d,axis=1,keepdims=True); d*=np.minimum(1,(.16 if hip else .040)/np.maximum(l,1e-9))
        if hip: d[np.abs(P0[:,0])<1e-7]*=.5
        D_[k]=d
        # 右边：左右点一一对应
    n=int(R['half']); ix,sg=R['idx'],R['sg']; full={}
    pos={(int(i),int(s)):v for v,(i,s) in enumerate(zip(ix,sg))}; mi=np.array([pos[(int(i),-int(s))] if s!=0 else v for v,(i,s) in enumerate(zip(ix,sg))])
    for k,d in D_.items(): full[k]=d; full[k[:-1]+'R']=d[mi]*[-1,1,1]
    return full
_D=None
def shape(vals):
    global _D
    if _D is None: _D=build()
    return R['P']+sum(v*_D[k] for k,v in vals.items())
def auto(pose):
    """每个键的值 = 该骨局部转动（轴角，度）在键的轴上的分量，从起角到止角线性 0→1"""
    o={}
    for k,(b,_,_,ax,a0,a1) in KEYS.items():
        for s in'LR':
            q=pose.get(b[:-1]+s)
            if q is None: continue
            m=np.eye(3)
            for a,t in(q if isinstance(q,list) else [q]): m=m@rot(a,t)
            o[k[:-1]+s]=float(np.interp(_rv(m)@(ax if s=='L' else ax*[1,-1,-1]),*zip(*CURVE[k])))
    return o
def write_json(p):
    web=lambda v:[round(float(v[0]),5),round(float(v[2]),5),round(float(-v[1]),5)]; o={}
    for k,(b,_,_,ax,a0,a1) in KEYS.items():
        for s in'LR': o[k[:-1]+s]=dict(bone=b[:-1]+s,axis=web(ax if s=='L' else ax*[1,-1,-1]),curve=[[float(x_),float(y_)] for x_,y_ in CURVE[k]])
    json.dump({'说明':'网页坐标。取该骨相对静止姿势的局部转动，化成轴角向量（度，方向为转轴），和 axis 点乘得角度 a；形变值 = 在 curve（[角度,值] 折线）上线性插值，两端以外取端点值。骨头静止时局部坐标轴须与世界轴平行（rig.json 的骨都这样建），否则先把 axis 换到骨的静止坐标。','keys':o},open(p,'w',encoding='utf8'),ensure_ascii=False,indent=1)
def corr(n,p,Q):
    v=auto(p); return lbs(p,shape(v)) if v else Q
