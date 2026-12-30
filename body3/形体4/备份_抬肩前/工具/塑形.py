# python 塑形.py 输出.npz [起点圈.npz]   加过圈的走线 → 贴到 体块.py 上。头、手、脚、前臂不动
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
import numpy as np, scipy.sparse as sp, 体块 as B, 骨 as G
from collections import defaultdict
d=np.load(sys.argv[2] if len(sys.argv)>2 else H+'/起点圈.npz'); P0,F,mi=d['P'],d['F'],d['mi']; n=len(P0); o=np.load(H+'/起点.npz'); n0=len(o['P']); mid=np.abs(P0[:,0])<1e-6
nb=defaultdict(set); EF=defaultdict(list); fd=defaultdict(list)
for i,q in enumerate(F):
    for k in range(4): a,b=q[k],q[(k+1)%4]; nb[a].add(b); nb[b].add(a); EF[(min(a,b),max(a,b))].append(i); fd[a].append(q[(k+2)%4])
tag=np.zeros(n,int); tag[:n0]=o['tag']
for v in range(n0,n):                                        # 新点跟上下邻点走
    t=[tag[x] for x in nb[v] if x<n0]; tag[v]=1 if t and all(x==1 for x in t) else 0
I=[];J=[];Vx=[];Vy=[];LI=[];LJ=[];Lx=[];Ly=[]
for v in range(n):
    e=[(x,1) for x in nb[v]]; g=[(x,1) for x in fd[v]]
    if mid[v]: e+=[(x,-1) for x in nb[v] if not mid[x]]; g+=[(x,-1) for x in fd[v] if not mid[x]]
    m=len(e); den=m*(m+5)
    for x,s in e: I.append(v);J.append(x);Vx.append(s/m);Vy.append(1/m)
    LI.append(v);LJ.append(v);Lx.append(m*m/den);Ly.append(m*m/den)
    for x,s in e: LI.append(v);LJ.append(x);Lx.append(4*s/den);Ly.append(4/den)
    for x,s in g: LI.append(v);LJ.append(x);Lx.append(s/den);Ly.append(1/den)
mk=lambda i,j,v:sp.csr_matrix((v,(i,j)),shape=(n,n)); Ax,Ay=mk(I,J,Vx),mk(I,J,Vy); Mx,My=mk(LI,LJ,Lx),mk(LI,LJ,Ly)
avg=lambda X:np.stack([Ax@X[:,0],Ay@X[:,1],Ay@X[:,2]],1); lim=lambda X:np.stack([Mx@X[:,0],My@X[:,1],My@X[:,2]],1)
# 能动多少：躯干、胯、大腿全动；到肩头、膝、颈根渐渐为 0
z=P0[:,2]; s=lambda t:(lambda u:u*u*(3-2*u))(np.clip(t,0,1)); i,u,_=B.arm_param(P0); at=B.臂t[i]+u*(B.臂t[1]-B.臂t[0])
w=np.where(np.isin(tag,(3,4,5)),0,1.)*s((z-.47)/.05)*s((1.232-z)/.02); w=np.where((tag==2)|((tag==0)&(P0[:,0]>.105)&(z>1.0)),w*s((.42-at)/.30),w); fr=w>0; fi=np.where(fr)[0]; w=w[:,None]
L0=lim(P0); Q=L0.copy(); Q[fi]=B.proj(Q[fi],8,.01)
r=np.where(tag==0,.45,.15)[:,None]
for it in range(70):                                         # 沿面铺匀走线，再贴回去
    a=avg(Q); X=Q+(a-Q)*r*(1 if it<50 else .4); X[mid,0]=0; Q[fi]=B.proj(X[fi],1,.02); Q[mid,0]=0
Q[fi]=B.proj(Q[fi],4); Q=L0+(Q-L0)*w
X=P0.copy()
for _ in range(16): R=Q-lim(X); X[fi]+=.8*R[fi]; X[mid&fr,0]=0
lo=np.where(fr&~mid&(z<.80)&(z>.3),np.clip((.745-z)/.05,0,1)*.0035+.0004,-1); X[:,0]=np.where(lo>0,np.maximum(X[:,0],lo),X[:,0])
for _ in range(2):
    for lam in(.35,-.37): a=avg(X); X[fi]+=(lam*w*(a-X))[fi]; X[mid&fr,0]=0
X[~fr]=P0[~fr]; X[:,0]=np.where(lo>0,np.maximum(X[:,0],lo),X[:,0])
e=np.abs(B.f(lim(X)[w[:,0]>.99]))*1000; print('离体块 毫米 最大/平均',e.max().round(2),e.mean().round(3),'动了',(np.abs(X-P0).max(1)>1e-6).sum(),'最多',(np.linalg.norm(X-P0,axis=1).max()*1000).round(1),'头手脚动',np.abs(X-P0)[tag>=3].max())
W,ta=G.weights(X,F,tag); np.savez(sys.argv[1],P=X,F=F,mi=mi,tag=tag,Q=Q,W=W,t=ta,关节名=np.array(list(G.关节)),关节=np.array(list(G.关节.values())))
# 侧面轮廓 和 截面宽
S=[lim(X)[:,k] for k in range(3)]; b=np.isin(tag,(0,1))&(S[0]<.135)&~((S[0]>.10)&(S[2]>1.0)); print('  高   前   后   厚 | 中线后  半宽')
for h in(1.20,1.17,1.13,1.10,1.06,1.02,.99,.965,.93,.89,.85,.82,.80,.77,.74,.70,.66,.62,.56,.50):
    zz=np.array([h]*61); xs=np.linspace(0,.12,61); ys=np.linspace(-.12,.12,481); GX,GY=np.meshgrid(xs,ys,indexing='ij'); v=B.f(np.stack([GX.ravel(),GY.ravel(),np.full(GX.size,h)],1)).reshape(GX.shape)<0
    if not v.any(): continue
    yy=ys[v.any(0)]; m0=ys[v[0]]; xx=xs[v.any(1)]; print(f'{h:.3f} {yy.min()*1000:5.0f} {yy.max()*1000:5.0f} {np.ptp(yy)*1000:5.0f} | {m0.max()*1000 if len(m0) else 0:5.0f} {xx.max()*1000:5.0f}')
