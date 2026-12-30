# 用法：python 塑形.py 输出.npz   （起点走线 → 贴到体块上；颈以上按 脖子位移.py）
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,os.path.dirname(H)]
import numpy as np, scipy.sparse as sp, 体块 as B, 脖子位移 as N
from collections import defaultdict
R=os.path.dirname(H)+'/'; d=np.load(R+'工具/起点.npz'); P0,F,mi=d['P'],d['F'],d['mi'].copy(); n=len(P0)
脚移=np.array([-.0035,.008,0]); P=P0.copy()
nb=defaultdict(set); EF=defaultdict(list)
for i,q in enumerate(F):
    for a,b in zip(q,np.roll(q,-1)): nb[a].add(b); nb[b].add(a); EF[(min(a,b),max(a,b))].append(i)
def loop(a,b):
    L=[a,b]
    while len(nb[L[-1]])==4 and len(L)<200:
        p,c=L[-2:]; s=set(F[EF[(min(p,c),max(p,c))]].ravel()); m=[x for x in nb[c] if x not in s]
        if len(m)!=1: return None
        if m[0]==a: return L
        L.append(m[0])
rings=[]; seen=set()
for a in range(n):
    for b in nb[a]:
        if (min(a,b),max(a,b)) in seen: continue
        L=loop(a,b)
        if L and len(L)==16 and P0[L,0].min()>1e-4 and P0[L,2].max()<1.25: rings.append(L); seen|={(min(x,y),max(x,y)) for x,y in zip(L,L[1:]+L[:1])}
legs=sorted([L for L in rings if P0[L,2].max()<.76 and P0[L,2].min()>.09 and P0[L,0].max()<.13],key=lambda L:-P0[L,2].mean())
arms=sorted([L for L in rings if P0[L,2].max()>.785 and P0[L,2].min()>.76],key=lambda L:-P0[L,2].mean())
print('腿环',len(legs),'臂环',len(arms))
tag=np.zeros(n,int)     # 1 腿 2 臂 3 手 4 脚 5 头
hv=np.unique(F[mi<4]); tag[hv]=5; tag[(P0[:,2]<.0999)]=4
wr=arms[-1]; q=[v for v in range(n) if P0[v,0]>.262 and P0[v,2]<.80 and v not in set(sum(arms,[]))]; tag[q]=3
P[hv]+=N.位移(P0[hv]); P[tag==4]+=脚移; ank=[v for v in legs[-1]]; P[ank]+=脚移
踝=P[ank].mean(0); 外撇=np.radians(7); q=np.r_[np.where(tag==4)[0],ank]; q=np.unique(q); c,s_=np.cos(外撇),np.sin(外撇); c_外,s_外=c,s_; X=P[q]-踝; P[q]=踝+np.stack([c*X[:,0]-s_*X[:,1],s_*X[:,0]+c*X[:,1],X[:,2]],1)
W0=P0[wr].mean(0); 手移=B.腕-W0; 
# 占位手：放大到新手的大小（伸直 146 毫米），腕口按前臂的粗细接顺
手长,旧手长=.146,.127; ax,ou,fr=B.臂向[-12],B.臂外[-12],B.臂前[-12]; hvv=np.r_[np.where(tag==3)[0],wr]; r=P0[hvv]-W0; rw=P0[wr]-W0
s0,s1=np.ptp(rw@ou)/2,np.ptp(rw@fr)/2; o_,n_,f_,b_=B._A(np.array([2.0]))[0]; g=手长/旧手长; k=1-np.clip((r@ax)/.030,0,1); k=k*k*(3-2*k)
P[hvv]=B.腕+np.outer(r@ax,ax)*g+np.outer((r@ou)*(g*(1-k)+k*(o_+n_)/2/s0)+k*(o_-n_)/2,ou)+np.outer((r@fr)*(g*(1-k)+k*(f_+b_)/2/s1)+k*(f_-b_)/2,fr)
for L in legs[:-1]:
    q=P0[L]; z=q[:,2]; c=(q.min(0)+q.max(0))/2; h=(q.max(0)-q.min(0))/2; xo,xi,yf,yb=B._L(z).T; P[L,0]=(xo+xi)/2+(q[:,0]-c[0])/h[0]*(xo-xi)/2; P[L,1]=(yf+yb)/2+(q[:,1]-c[1])/h[1]*(yb-yf)/2; tag[L]=1
tag[ank]=4
C=np.array([P0[L].mean(0) for L in arms]); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; e=np.argmin([abs(c[2]-.970) for c in C]); first=5
tt=np.where(s<=s[e],.30+(s-s[first])/(s[e]-s[first])*(1-.30),1+(s-s[e])/(s[-1]-s[e]))
for j,L in enumerate(arms[:-1]):
    if j<first: continue
    t=tt[j]; i=np.argmin(abs(B.臂t-t)); T1=B.臂向[i]; T0=C[min(j+1,len(C)-1)]-C[j-1]; T0/=np.linalg.norm(T0); v=np.cross(T0,T1); c=T0@T1; K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); Ro=np.eye(3)+K+K@K/(1+c)
    r=P0[L]-C[j]; r=r-np.outer(r@T0,T0); P[L]=np.array([np.interp(t,B.臂t,B.臂线[:,k]) for k in range(3)])+r@Ro.T; tag[L]=2
tag[wr]=3
# 整体网的平均算子（含镜像）
mid=np.abs(P0[:,0])<1e-6; I=[];J=[];Vx=[];Vy=[]; LI=[];LJ=[];Lx=[];Ly=[]
E2=defaultdict(set); D2=defaultdict(list)
fd=defaultdict(list)
for q in F:
    for k in range(4): fd[q[k]].append(q[(k+2)%4])
full=np.zeros(n,bool); cnt=defaultdict(int)
for (a,b),fs in EF.items():
    if len(fs)==1 and not (mid[a] and mid[b]): full[[a,b]]=True
op=~full                                                   # 口腔开口不管
for v in range(n):
    e=[(x,1) for x in nb[v]]; g=[(x,1) for x in fd[v]]
    if mid[v]: e+=[(x,-1) for x in nb[v] if not mid[x]]; g+=[(x,-1) for x in fd[v] if not mid[x]]
    m=len(e)
    for x,s_ in e: I.append(v);J.append(x);Vx.append(s_/m);Vy.append(1/m)
    den=m*(m+5); LI.append(v);LJ.append(v);Lx.append(m*m/den);Ly.append(m*m/den)
    for x,s_ in e: LI.append(v);LJ.append(x);Lx.append(4*s_/den);Ly.append(4/den)
    for x,s_ in g: LI.append(v);LJ.append(x);Lx.append(s_/den);Ly.append(1/den)
mk=lambda i,j,v:sp.csr_matrix((v,(i,j)),shape=(n,n))
Ax,Ay=mk(I,J,Vx),mk(I,J,Vy); Mx,My=mk(LI,LJ,Lx),mk(LI,LJ,Ly)
avg=lambda X:np.stack([Ax@X[:,0],Ay@X[:,1],Ay@X[:,2]],1); lim=lambda X:np.stack([Mx@X[:,0],My@X[:,1],My@X[:,2]],1)
free=(tag<3); fi=np.where(free)[0]
w=np.where(tag==0,.5,.12); [w.__setitem__(L,max(.12,.5-.05*j)) for j,L in enumerate(arms[:-1])]; w=w[:,None]     # 躯干肩颈多松一松，四肢环保持间距
SK=8; nit=int(os.environ.get('NIT',80))
Q=P.copy(); zone=(tag==0)&~((P0[:,2]<1.115)&(P0[:,0]<.112))          # 肩颈一带先拉成一张没有褶的膜，再贴上去
Q[fi]=np.where(zone[fi,None],Q[fi],B.proj(Q[fi],6)); zi=np.where(zone)[0]
Dp=Q-P0; Dp[zi]=0
for _ in range(600): a=avg(Dp); Dp[zi]=a[zi]; Dp[mid&free,0]=0      # 只把位移铺匀，原来的形还在
Q[zi]=(P0+Dp)[zi]
for it in range(nit):
    a=avg(Q); ww=w*(1 if it<nit*.7 else .5); X=Q+(a-Q)*ww; Q[fi]=B.proj(X[fi],1,.003 if it<30 else .02); Q[mid&free,0]=0
Q[fi]=B.proj(Q[fi],4)
neck=free&(Q[:,2]>1.222)&(np.abs(Q[:,0])<.07); ni=np.where(neck)[0]; k=np.clip((Q[ni,2]-1.222)/.02,0,1)[:,None]   # 颈根和头那一圈接顺
for _ in range(60):
    for lam in(.5,-.52): a=avg(Q); Q[ni]+=lam*k*(a-Q)[ni]; Q[mid&free,0]=0
# 反求控制点：细分后的曲面落在 Q 上
hold=~free; X=Q.copy(); L0=lim(P); 
for _ in range(14):
    r=Q-lim(X); X[fi]+=.8*r[fi]; X[mid&free,0]=0
lo=np.where(free&~mid&(P0[:,2]<.80),np.clip((.745-P0[:,2])/.05,0,1)*.0035+.0004,-1); X[:,0]=np.where(lo>0,np.maximum(X[:,0],lo),X[:,0])     # 两腿内侧不互穿
# 揉掉残余的小波纹（正反各一次，不缩水）
for _ in range(int(os.environ.get('TAU',2))):
    for lam in(.35,-.37): a=avg(X); X[fi]+=lam*(a-X)[fi]; X[mid&free,0]=0
X[:,0]=np.where(lo>0,np.maximum(X[:,0],lo),X[:,0])
sa=(X-B.腕)@ax; wk=np.where(np.isin(tag,(2,3))&(X[:,0]>.24),np.clip(1-np.abs(sa+.001)/.020,0,1),0)[:,None]; wk=wk*wk*(3-2*wk)
for _ in range(14):                                         # 腕口接缝揉平
    for lam in(.5,-.48): a=avg(X); X=X+lam*wk*(a-X)
sa=np.linalg.norm(X-踝,axis=1); wk=np.where(np.isin(tag,(1,4)),np.clip(1-np.abs(X[:,2]-.102)/.028,0,1),0)[:,None]; wk=wk*wk*(3-2*wk)
for _ in range(10):
    for lam in(.5,-.48): a=avg(X); X=X+lam*wk*(a-X)
print('离体块 毫米 最大/平均',round(abs(B.f(lim(X)[fi])).max()*1000,2),round(abs(B.f(lim(X)[fi])).mean()*1000,3)); 
for i,q in enumerate(F):                                   # 左前臂错标的布面改回皮肤
    if mi[i]==5 and P0[q,2].min()>.95 and P0[q,2].max()<1.12 and P0[q,0].max()<.112: mi[i]=4     # 肋侧两块漏标的
    if mi[i]==4 and (np.isin(tag[q],(2,3)).sum()>=3) and P0[q,2].max()<1.0 and P0[q,0].min()>.13: mi[i]=5
rj=np.full(n,-1)
for j,L in enumerate(arms): rj[L]=j
for i,q in enumerate(F):                                   # 袖口处布和皮肤的分界放在整圈边上
    if (rj[q]>=0).all() and mi[i] in(4,5): mi[i]=5 if rj[q].min()>=SK else 4
import 骨 as G; Wb,ta=G.weights(X,F,tag); np.savez(sys.argv[1],P=X,F=F,mi=mi,tag=tag,Q=Q,W=Wb,t=ta,踝=踝,脚移=脚移,脚转=np.array([[c_外,-s_外,0],[s_外,c_外,0],[0,0,1]]),关节名=np.array(list(G.关节)),关节=np.array(list(G.关节.values())))
