# 走线照视频：每指一圈 12 边、关节三圈、指根方格收口（3 变 1）、指间一条蹼、拇指从掌侧 3×3 的洞里长出来（圈圈绕着大鱼际）
# 形状全部贴到 塑形.py 的皮肤上，再反解控制点，让细分后的面落在皮肤上
import numpy as np, sys, json
sys.path.insert(0,'G:/Firelily_game/model3d/body3/tools')
import cc, 塑形, 解剖 as A
from 塑形 import Hand,SC,RX
H=Hand(); f=H.f; K4='食中无小'
V=[]; tag=[]; Fc=[]; fix=[]; info=[]
def v(p,lock=1.0,t=''): V.append(np.array(p,float)); fix.append(lock); tag.append(t); return len(V)-1
def quad(*q): Fc.append(list(q))
TH=np.radians([135,105,75,45,15,-15,-45,-75,-105,-135,-165,165])
def fpt(g,s,th,o=0.,tip=5.):
    """指上一点；s 弧长（可逐点不同），o 指尖帽里走多远（0-1）"""
    p=g.pt(min(s,g.L),th)
    if o>0: c=g.C[-1]; q=p-c; q=q*np.sqrt(max(0,1-o*o)); p=c+q+g.F[-1][:,0]*o*tip
    return p
ROOT={}; CAP={}; RINGS={}
def bridge(a,b,n=None,closed=True):
    n=len(a)
    for i in range(n if closed else n-1): j=(i+1)%n; quad(a[i],a[j],b[j],b[i])
def cap(r):
    """12 点圈收成 3×3 方格；r[0..3] 上边，r[3..6] 小指侧，r[6..9] 下边，r[9..0] 拇指侧"""
    p=[V[i] for i in r]; g=[[None]*4 for _ in range(4)]
    g[0]=[r[0],r[1],r[2],r[3]]; g[3]=[r[9],r[8],r[7],r[6]]; g[1][0],g[2][0]=r[11],r[10]; g[1][3],g[2][3]=r[4],r[5]; return g
def finger(k):
    g=f[k]; b=getattr(g,'b',0); c=g.c; tip=g.cap[1]; L1=c[1]-b
    if k!='拇': sr=[(b+L1*.58,1),(b+L1*.79,1),(c[1]-3.2,1),(c[1],1),(c[1]+3.2,1)]
    else: sr=[(c[1]-3.4,.6),(c[1]+.2,1),(c[1]+3.8,1),((c[1]+c[2])/2+.5,1)]
    j,l=(c[1],c[2]) if k!='拇' else (None,c[2])
    if k!='拇': sr+=[(j+3.2+(l-j-5.8)*.36,1),(j+3.2+(l-j-5.8)*.70,1)]
    sr+=[(l-2.8,1),(l,1),(l+2.8,1)]; e=g.L; sr+=[(l+2.8+(e-l-2.8)*.40,1),(l+2.8+(e-l-2.8)*.78,1)]
    R=[[v(fpt(g,s,t),w,k) for t in TH] for s,w in sr]
    if k=='拇':
        wd=np.array([.75,.55,.35]); i0=int(c[1]/.4)
        for r,amt in ((0,4.5),(1,2.6),(2,1.0)):
            for q_,t in zip(R[r],TH): V[q_]=fpt(g,sr[r][0]+amt*max(0,float((g.F[i0][:,1]*np.cos(t)+g.F[i0][:,2]*np.sin(t))@wd)),t)
    R.append([v(fpt(g,e,t,.42,tip),1,k) for t in TH])
    r=[v(fpt(g,e,t,.80,tip),1,k) for t in TH]; R.append(r)
    for a,b_ in zip(R,R[1:]): bridge(a,b_)
    G=cap(r); 
    for y in(1,2):
        for x in(1,2): t=np.radians({(1,1):135,(1,2):45,(2,1):-135,(2,2):-45}[(y,x)]); G[y][x]=v(fpt(g,e,t,.965,tip),1,k)
    for y in range(3):
        for x in range(3): quad(G[y][x],G[y][x+1],G[y+1][x+1],G[y+1][x])
    RINGS[k]=R; return R[0]
def root(k,sT,sB,off=0):
    g=f[k]; b=g.b; L1=g.c[1]-b; s=[sT]*4+[sT*.65+sB*.35,sT*.3+sB*.7]+[sB]*4+[sT*.3+sB*.7,sT*.65+sB*.35]; return [b+L1*x+off for x in s]
K0,KA={},{}
for k in K4:
    r1=finger(k); g=f[k]; K0[k]=[v(fpt(g,s,t),.0,'根') for s,t in zip(root(k,.33,.43),TH)]; bridge(K0[k],r1)
# 蹼
for a,b in zip(K4,K4[1:]):
    A_=[K0[a][i] for i in(3,4,5,6)]; B=[K0[b][i] for i in(0,11,10,9)]
    for i in range(3): quad(A_[i],B[i],B[i+1],A_[i+1])
def ringK(D): return [D[k][i] for k in K4 for i in range(4)]+[D['小'][4],D['小'][5]]+[D[k][i] for k in K4[::-1] for i in(6,7,8,9)]+[D['食'][10],D['食'][11]]
# KA：掌指关节上的一圈（36 点）。只要背、掌和两外侧的点
def ka(k,i):
    g=f[k]; b=g.b; L1=g.c[1]-b
    if i<4: return b+3.2
    if i in(6,7,8,9): return b+L1*.43-9.5
    return b+(3.2+L1*.43-9.5)/2
need={k:[0,1,2,3,6,7,8,9]+([4,5] if k=='小' else [])+([10,11] if k=='食' else []) for k in K4}
KA={k:{i:v(fpt(f[k],ka(k,i),TH[i]),0,'掌') for i in need[k]} for k in K4}
a,b=ringK(K0),ringK(KA); bridge(b,a)
# KB：20 点。3 变 1
def xy(x,y,z): return v((x*(A.PL if x>12 else 1),y*(1.08 if x>12 else 1),z),0,'掌')
mcp={k:H.R[k][0][1] for k in K4}; tD={k:H.R[k][1][0] for k in K4}
KBd,KBp=[],[]
for k in K4:
    m,F0=mcp[k],tD[k]; w=塑形.W[k][0]
    KBd+= [v(m-F0[:,0]*8.5+F0[:,1]*q*w*.62+F0[:,2]*9,0,'掌') for q in(-1,1)]; KBp+=[v(m-F0[:,0]*6.5+F0[:,1]*q*w*.62-F0[:,2]*12,0,'掌') for q in(-1,1)]
def three(a,b0,b1,flip,at=.5):
    """a 四点（远端）→ b0 b1（近端）"""
    P=[V[i] for i in a]; q=[V[b0],V[b1]]; c1=v(P[1]*.5+(q[0]*.68+q[1]*.32)*.5,0,'掌'); c2=v(P[2]*.5+(q[0]*.32+q[1]*.68)*.5,0,'掌')
    for F_ in ((b0,c1,a[1],a[0]),(c1,c2,a[2],a[1]),(c2,b1,a[3],a[2]),(b0,b1,c2,c1)): quad(*(F_ if not flip else F_[::-1]))
for n,k in enumerate(K4):
    three([KA[k][i] for i in(0,1,2,3)],KBd[2*n],KBd[2*n+1],False); three([KA[k][i] for i in(9,8,7,6)],KBp[2*n],KBp[2*n+1],True)
    if n<3: q=K4[n+1]; quad(KBd[2*n+1],KBd[2*n+2],KA[q][0],KA[k][3]); quad(KBp[2*n+2],KBp[2*n+1],KA[k][6],KA[q][9])
def side(F0,m,sg,w,x): return [v(m-F0[:,0]*x+F0[:,1]*sg*w+F0[:,2]*z,0,'掌') for z in(3,-5)]
uB=side(tD['小'],mcp['小'],1,8.5,8.5); rB=side(tD['食'],mcp['食'],-1,9,8.5)
L_=[KBd[7],uB[0],uB[1],KBp[7]]; La=[KA['小'][i] for i in(3,4,5,6)]
for i in range(3): quad(L_[i],L_[i+1],La[i+1],La[i])
R_=[KBd[0],rB[0],rB[1],KBp[0]]; Ra=[KA['食'][i] for i in(0,11,10,9)]
for i in range(3): quad(R_[i+1],R_[i],Ra[i],Ra[i+1])
# 掌：q1..q4 四行 20 列，拇指洞在拇指侧三行之间
from scipy.interpolate import PchipInterpolator as Pc
def rows():
    out=[]
    for n,(xd,xp,xs) in enumerate(((50,49,50),(39,37.5,39),(27.5,25.5,27),(16,13.5,14.5))):
        yr=[-26.0,-24.5,-22.0,-19.5][n]; yu=[27,25.5,23.5,21.5][n]; fr=np.array([0,.17,.29,.43,.56,.70,.82,1.]); d=[xy(xd+(3 if 1<j<5 else 0)*(1 if n<3 else .5),yr+(yu-3-yr)*q,14) for j,q in enumerate(fr)]
        y0=[-20,-13.5,-9.5,-9.0][n]; y1=yu-4; fp=np.array([0,.16,.30,.45,.60,.74,.87,1.]); p=[xy(xp+(0 if j else [0,0,-1,-2][n]),y0+(y1-y0)*q,-24) for j,q in enumerate(fp)]
        u=[xy(xs,yu+2,1),xy(xs,yu+2,-8)]
        r=[xy(50,-29,-3),xy(49.5,-26,-10)] if n==0 else ([xy(9,-25,-1),xy(8.5,-20,-13)] if n==3 else None)
        out.append((d,u,p,r))
    return out
Q=rows(); up=(KBd,uB,KBp,rB)
def strips(up,lo,rad=True):
    d0,u0,p0,r0=up; d1,u1,p1,r1=lo
    for i in range(len(d0)-1): quad(d1[i],d1[i+1],d0[i+1],d0[i])
    U0=[d0[-1],*u0,p0[-1]]; U1=[d1[-1],*u1,p1[-1]]
    for i in range(3): quad(U1[i],U1[i+1],U0[i+1],U0[i])
    for i in range(len(p0)-1): quad(p1[i+1],p1[i],p0[i],p0[i+1])
    if rad:
        X0=[d0[0],*r0,p0[0]]; X1=[d1[0],*r1,p1[0]]
        for i in range(3): quad(X1[i+1],X1[i],X0[i],X0[i+1])
strips(up,Q[0])
for a,b in zip(Q,Q[1:]): strips(a,b,False)
# q4 → q5：背、掌各 3 变 1；q5 q6 腕口
def low(x,sc):
    d=[xy(x,y*sc,16) for y in(-14,-8,-2.8,2.8,8,14)]; p=[xy(x,y*sc,-18) for y in(-14,-8,-2.8,2.8,8,14)]; return d,[xy(x,21*sc,3),xy(x,21*sc,-5)],p,[xy(x,-22*sc,3),xy(x,-22*sc,-5)]
Q5=low(5.5,1.0); d4,u4,p4,r4=Q[3]; d5,u5,p5,r5=Q5
quad(d5[0],d5[1],d4[1],d4[0]); quad(d5[1],d5[2],d4[2],d4[1]); three(d4[2:6],d5[2],d5[3],False); quad(d5[3],d5[4],d4[6],d4[5]); quad(d5[4],d5[5],d4[7],d4[6])
quad(p5[1],p5[0],p4[0],p4[1]); quad(p5[2],p5[1],p4[1],p4[2]); three(p4[2:6],p5[2],p5[3],True); quad(p5[4],p5[3],p4[5],p4[6]); quad(p5[5],p5[4],p4[6],p4[7])
for i in range(3): a=[d4[7],*u4,p4[7]]; b=[d5[5],*u5,p5[5]]; quad(b[i],b[i+1],a[i+1],a[i]); a=[d4[0],*r4,p4[0]]; b=[d5[0],*r5,p5[0]]; quad(b[i+1],b[i],a[i],a[i+1])
Q6=low(-1.5,.95); strips(Q5,Q6)
RG=np.load('tmp/body.npz')['ring']/SC; RG[:,0]+=RX; RG=RG[np.argsort(-np.arctan2(RG[:,2],RG[:,1]))]      # 新身体的腕口 16 点，原样用
q6=[*Q6[0],*Q6[1],*Q6[2][::-1],*Q6[3][::-1]]                       # 背（拇→小）、小侧、掌（小→拇）、拇侧：绕一圈
def match(R,T):
    T=np.array(T); return min((float(np.sum((np.roll(R[::d],k,0)-T)**2)),d,k) for d in(1,-1) for k in range(len(R)))[1:]
d,k=match(RG[:,1:],[V[i][1:] for i in q6]); RG=np.roll(RG[::d],k,0); ringv=[v(p,2,'腕') for p in RG]; bridge(ringv,q6)
# 拇指
rt=finger('拇'); g=f['拇']
hole=[Q[0][0][0],Q[1][0][0],Q[2][0][0],Q[3][0][0],Q[3][3][0],Q[3][3][1],Q[3][2][0],Q[2][2][0],Q[1][2][0],Q[0][2][0],Q[0][3][1],Q[0][3][0]]

hP=np.array([V[i] for i in hole]); c0=hP.mean(0); r0=np.array([fpt(g,g.c[1]*.8,t) for t in TH]); d,k=match(r0-r0.mean(0),hP-c0); idx=np.roll(np.arange(12)[::d],k); print('拇指圈方向',d,'错位',k)
prev=hole
for u,s_ in ((.34,.40),(.62,.64),(.86,.84)):
    q=np.array([fpt(g,g.c[1]*s_,TH[i]) for i in idx]); r=[v(p,0,'鱼际') for p in hP*(1-u)+q*u]; bridge(prev,r); prev=r
bridge(prev,[rt[i] for i in idx])
V=np.array(V); fix=np.array(fix); n=len(V)
E=cc.edges_of(Fc); bad=[e for e,x in E.items() if len(x)>2]; bd=[e for e,x in E.items() if len(x)==1]; print('点',n,'面',len(Fc),'非流形',len(bad),'边界边',len(bd)); assert not bad and len(bd)==16
Ek=np.array(list(E)); val=np.zeros(n); np.add.at(val,Ek[:,0],1); np.add.at(val,Ek[:,1],1); print('极点',{int(k):int((val==k).sum()) for k in np.unique(val)})
def grad(P,h=.05):
    I=np.eye(3)*h; return np.stack([H(P+I[i])-H(P-I[i]) for i in range(3)],1)/(2*h)
def proj(P,it=4,lim=6.):
    for _ in range(it):
        d=H(P); G=grad(P); g2=(G*G).sum(1)+1e-6; st=(d/g2)[:,None]*G; l=np.linalg.norm(st,axis=1,keepdims=True); P=P-st*np.minimum(1,lim/np.maximum(l,1e-9))
    return P
mv=np.where(fix==0)[0]; half=np.where(fix==.6)[0]; W=np.zeros(n); W[mv]=1; W[half]=.4
def avg(P): c=np.zeros_like(P); np.add.at(c,Ek[:,0],P[Ek[:,1]]); np.add.at(c,Ek[:,1],P[Ek[:,0]]); return c/val[:,None]
T=V.copy(); m=W>0; T[m]=proj(T[m],8)
isrt=np.array([t=='根' for t in tag]); W[isrt]=.35; ka_=np.array([t=='掌' for t in tag]); kai=np.array(ringK(KA)); W[kai]=.4
for it in range(40):
    Q_=avg(T); T[m]=T[m]+(Q_-T)[m]*(.5*W[m])[:,None]; T[m]=proj(T[m],2)
# 反解控制点：细分两档后的点贴皮肤
import scipy.sparse as sp
def linS(F):                                                      # 稀疏线性算子
    I_=np.eye(n); S,G=cc.subdiv(F,I_); S,G=cc.subdiv(G,S); return sp.csr_matrix(S),np.array(G)
S,G2=linS(Fc); X=T.copy(); free=fix<2; nw=np.asarray(S.sum(0)).ravel()
rg=np.zeros(n,bool); rg[ringv]=True
for it in range(60):                                              # 先让原点到位
    X[free]+=.8*(T-(S@X)[:n])[free]
    dl=X-T; l=np.linalg.norm(dl,axis=1,keepdims=True); X=T+dl*np.minimum(1,3.0/np.maximum(l,1e-9)); X[rg]=T[rg]
print('原点误差',np.abs(T-(S@X)[:n]).max().round(3))
near=lambda Y:Y[:,0]>RX+2
for it in range(25):                                              # 再让整张面贴皮肤，切向顺一顺
    Y=S@X; d=H(Y); g_=grad(Y); g_/=np.linalg.norm(g_,axis=1,keepdims=True)+1e-9; d=np.clip(d,-1.5,1.5)*near(Y); st=(S.T@(d[:,None]*g_))/nw[:,None]
    X[free]-=1.1*st[free]
    if it%3==0: Q_=avg(X); N_=grad(X); N_/=np.linalg.norm(N_,axis=1,keepdims=True)+1e-9; t_=Q_-X; t_-=N_*(t_*N_).sum(1,keepdims=True); X[m]+=t_[m]*(.25*W[m])[:,None]
pw=np.array([.08 if t in('掌','鱼际') else (.5 if t=='根' else 0) for t in tag]); pw[ringv]=0
for sg in(1,1,-.55): X=X+(avg(X)-X)*(pw*sg)[:,None]
q_=np.array([.5 if t in('掌','根') else 0 for t in tag])*np.clip((-X[:,2]-2)/5,0,1)*np.clip((X[:,0]-47)/6,0,1); q_[ringv]=0      # 指根下的肉垫连成一条，不留小坑
for sg in [1,1,-.5]*3: X=X+(avg(X)-X)*(q_*sg)[:,None]
m5=np.array([mcp[k] for k in K4]); xc=np.interp(X[:,1],m5[:,1],m5[:,0]); pal=np.array([1. if t in('掌','根') else 0 for t in tag])*np.clip((-X[:,2]-3)/6,0,1); pal[ringv]=0; ed=np.clip((X[:,1]-m5[0,1]+9)/9,0,1)*np.clip((m5[-1,1]+3-X[:,1])/16,0,1)
g_=lambda c,w:np.exp(-((X[:,0]-xc-c)/w)**2)*pal*ed; X[:,2]+=-1.7*g_(4.5,9.0)+1.3*g_(-12,8.0)      # 指根下拉出一条横垫，垫后面压出浅谷
hy=np.exp(-((X[:,0]-31)/17)**2-((X[:,1]-19)/9)**2)*pal; X[:,2]-=1.1*hy                              # 小指侧再满一点
q_=np.array([.5 if t=='掌' else 0 for t in tag])*np.clip((-X[:,2]-2)/5,0,1)*np.exp(-((X[:,0]-11)/8)**2); q_[ringv]=0      # 掌根中间收口处揉平
for sg in [1,1,-.5]*2: X=X+(avg(X)-X)*(q_*sg)[:,None]
dw=np.array([.22 if t=='掌' else 0 for t in tag])*np.clip((X[:,2]+4)/6,0,1)*np.clip((52-X[:,0])/14,.12,1); dw[ringv]=0      # 手背：绷着一层软肉，把掌骨之间的沟揉浅
for sg in [1,1,-.6]*2: X=X+(avg(X)-X)*(dw*sg)[:,None]
X[:,2]+=1.0*np.exp(-((X[:,0]-34)/24)**2)*np.clip((X[:,2]-1)/9,0,1)*np.array([t in('掌','根') for t in tag])
g=f['拇']; q=np.array([fpt(g,g.c[1]-3.4,t) for t in TH]).mean(0); w_=np.clip(1-np.linalg.norm(X-q,axis=1)/19,0,1)*.6; w_[ringv]=0
for sg in(1,1,1,-.5): X=X+(avg(X)-X)*(w_*sg)[:,None]                       # 虎口和拇指根再揉一下
ap=X[prev[int(np.argmax([(X[i]-X[prev].mean(0))@np.array([.75,.55,.35]) for i in prev]))]]; w_=np.clip(1-np.linalg.norm(X-ap,axis=1)/15,0,1)**.7*.55; w_[ringv]=0; print('虎口最低点',ap.round(1))
for sg in [1,1,-.5]*5: X=X+(avg(X)-X)*(w_*sg)[:,None]
Y=S@X; d=H(Y)[near(Y)]; print('面到皮肤 均',np.abs(d).mean().round(3),'最大',np.abs(d).max().round(3))
# 面朝向统一，再整体朝外
def orient(F,P):
    F=[list(q) for q in F]; ed={}
    for i,q in enumerate(F):
        for x,y in zip(q,q[1:]+q[:1]): ed.setdefault((min(x,y),max(x,y)),[]).append(i)
    seen=[0]*len(F); st=[0]; seen[0]=1
    while st:
        i=st.pop(); q=F[i]
        for x,y in zip(q,q[1:]+q[:1]):
            for j in ed[(min(x,y),max(x,y))]:
                if seen[j]: continue
                r=F[j]
                if (x,y) in list(zip(r,r[1:]+r[:1])): F[j]=r[::-1]
                seen[j]=1; st.append(j)
    A_=np.array(F); q=P[A_]; nn=np.cross(q[:,2]-q[:,0],q[:,3]-q[:,1]); g_=grad(q.mean(1))
    return F if (nn*g_).sum()>0 else [r[::-1] for r in F]
Fc=orient(Fc,X); ns=n; nf=len(Fc); mat=[0]*nf
# 指甲：真甲面，5×5 点贴着皮肤弧面稍浮起，四周一圈薄边埋进肉里
NAIL={'食':(7.3,10.3),'中':(7.5,10.9),'无':(7.1,10.3),'小':(5.8,8.7),'拇':(9.4,11.6)}; X=[*X]; nail={}
for k in '食中无小拇':
    g=f[k]; nw_,nl=NAIL[k]; tip=g.cap[1]; s1=g.L+tip*(.64 if k!='拇' else .62); s0=s1-nl; P5=np.zeros((5,5,3)); th=np.zeros((5,5))
    for r,vv in enumerate((0,.2,.5,.8,1.)):
        wv=nw_/2*1.04*(.82,.97,1.0,.95,.80)[r]
        for c,uu in enumerate((-1,-.55,0,.55,1)):
            s_=s0+(s1-s0)*vv+[2.0,.8,0,-.6,-1.9][r]*uu*uu*(nw_/8.7); a_=uu*wv; o_=max(0,(s_-g.L)/tip); sh_=np.sqrt(1-min(.98,o_)**2); ss=min(s_,g.L); hw,hd=g.hw(ss)*sh_,g.hd(ss)*sh_; a_=np.clip(a_,-hw*.93,hw*.93)
            z=hd*(1-min(.97,abs(a_)/hw)**2.25)**(1/2.25); i=min(int(ss/.4),len(g.C)-1); P5[r,c]=g.C[-1 if o_>0 else i]+g.F[i][:,0]*(s_-(g.L if o_>0 else g.S[i]))+g.F[i][:,1]*a_+g.F[i][:,2]*z
            th[r,c]=.26+.10*(1-uu*uu)+(.0,.0,.05,.18,.40)[r]*(1-.5*uu*uu)
    q=proj(P5.reshape(-1,3),4); N5=grad(q); N5/=np.linalg.norm(N5,axis=1,keepdims=True); q=(q+N5*th.reshape(-1,1)).reshape(5,5,3); N5=N5.reshape(5,5,3)
    I=[[len(X)+5*r+c for c in range(5)] for r in range(5)]; X+=list(q.reshape(-1,3)); nf0=len(Fc)
    for r in range(4):
        for c in range(4): Fc.append([I[r][c],I[r][c+1],I[r+1][c+1],I[r+1][c]])
    per=[(0,c) for c in range(5)]+[(r,4) for r in range(1,5)]+[(4,c) for c in range(3,-1,-1)]+[(r,0) for r in range(3,0,-1)]; cen=q.mean((0,1)); Sk=[]
    for r,c in per: d_=q[r,c]-cen; m_=N5[r,c]; d_-=m_*(d_@m_); d_/=np.linalg.norm(d_); Sk.append(len(X)); X.append(q[r,c]+d_*.12-m_*(.75 if r<4 else .55))
    for t in range(16): a_,b_=per[t],per[(t+1)%16]; Fc.append([I[a_[0]][a_[1]],Sk[t],Sk[(t+1)%16],I[b_[0]][b_[1]]])
    U=[[None]*5 for _ in range(5)]                                 # 甲片底下封口（埋在肉里），整只手只剩腕口一个开口
    for t,(r,c) in enumerate(per): U[r][c]=Sk[t]
    for r in range(1,4):
        for c in range(1,4): U[r][c]=len(X); X.append(q[r,c]-N5[r,c]*.8)
    for r in range(4):
        for c in range(4): Fc.append([U[r][c],U[r+1][c],U[r+1][c+1],U[r][c+1]])
    Sk=Sk+[U[r][c] for r in range(1,4) for c in range(1,4)]
    q_=np.array(X)[np.array(Fc[nf0:nf0+16])]; 
    if (np.cross(q_[:,2]-q_[:,0],q_[:,3]-q_[:,1])*np.repeat(N5[2:3,2],16,0)).sum()<0: Fc[nf0:]=[r[::-1] for r in Fc[nf0:]]
    mat+=[1]*(len(Fc)-nf0); nail[k]=[I,Sk]
X=np.array(X); 
fl={k:H.R[k][0] for k in H.R}; m_=fl['中']; print('伸直手长 毫米',round((m_[1][0]+sum(np.linalg.norm(np.diff(m_[1:],axis=0),axis=1)))*SC,1),'放松时最远',round(float(X[:,0].max())*SC,1),'掌宽',round(float(np.ptp(X[(X[:,0]>48)&(X[:,0]<62)&(X[:,1]>-31)][:,1]))*SC,1))
print('总面数',len(Fc))
e0=list(cc.edges_of(Fc)); Y,G1=cc.subdiv(Fc,X); e1={e:i for i,e in enumerate(cc.edges_of(G1))}; n0,n1=len(X),len(Y); Y,G2=cc.subdiv(G1,Y)
WL=[[a,n1+e1[tuple(sorted((a,n0+i)))],n0+i,n1+e1[tuple(sorted((b,n0+i)))],b] for i,(a,b) in enumerate(e0)]; G2=np.array(G2); m2=np.repeat(mat,16)
np.savez('tmp/net.npz',X=X,F=np.array(Fc),P=Y,G=G2,mat=np.array(mat),ns=ns); np.savez(sys.argv[1],P=Y,F=G2,m=m2,W=np.array(WL))
json.dump({'tag':tag,'RINGS':RINGS,'ringv':ringv,'K0':K0,'KA':ringK(KA),'nail':nail},open('tmp/net.json','w'))
