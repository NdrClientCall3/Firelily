# python 接脖.py 进.npz 出.npz   脖子当成绕中轴的一张"半径表"r(方向,高)，在头那截和身体之间一起解成最顺的面；头那截动的量写成函数，存进 脖子位移.py
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/../参考']
import numpy as np, scipy.sparse as sp; from scipy.sparse.linalg import spsolve; from scipy.interpolate import griddata,RegularGridInterpolator as RG
d=dict(np.load(sys.argv[1])); P,F,mi,tag=d['P'],d['F'],d['mi'],d['tag']; n=len(P); mid=np.abs(P[:,0])<1e-7; s=lambda t:(lambda u:u*u*(3-2*u))(np.clip(t,0,1)); yc=-.010
nt=72; gt=np.linspace(-np.pi,np.pi,nt+1)[:-1]; gz=np.arange(1.225,1.3451,.0025); nz=len(gz)       # 方向 0 = 正后
# 接缝以下几排的高低先匀开，免得挤在一起压出一道印
nbr=[set() for _ in range(n)]
for f in F:
    for a_,b_ in zip(f,np.roll(f,-1)): nbr[a_].add(b_); nbr[b_].add(a_)
org=np.load(H+'/起点.npz'); hv=np.where(tag==5)[0]
import importlib; import 抬; h0=org['P'][hv]; P[hv]=h0+np.c_[np.zeros((len(hv),2)),抬.颈(h0)*(1-抬._s((np.hypot(h0[:,0],h0[:,1]+.010)-.058)/.008))]
rz=[v for v in range(n) if tag[v]==0 and P[v,2]>1.228 and np.hypot(P[v,0],P[v,1]+.01)<.064]; zz=P[:,2].copy()
for _ in range(60):
    q_={v:np.mean([zz[x] for x in nbr[v]]) for v in rz}
    for v in rz: zz[v]+=.5*(q_[v]-zz[v])
dzz=zz-P[:,2]; print('匀高低 最多',np.abs(dzz).max()*1000)
# 顺着面滑：高低变了，水平位置按原来那个高度的半径走
u=(np.arange(5)+.5)/5; U,V=np.meshgrid(u,u); U,V=U.ravel(),V.ravel(); c=P[F]; S=(c[:,0,None]*((1-U)*(1-V))[None,:,None]+c[:,1,None]*(U*(1-V))[None,:,None]+c[:,2,None]*(U*V)[None,:,None]+c[:,3,None]*((1-U)*V)[None,:,None]).reshape(-1,3); S=np.r_[S,P]; S=np.r_[S,S*[-1,1,1]]
r=np.hypot(S[:,0],S[:,1]-yc); th=np.arctan2(S[:,0],S[:,1]-yc); k=(S[:,2]>1.21)&(S[:,2]<1.36)&(r<np.where(S[:,2]>1.272,.062,.125)); q=np.c_[th*.045,S[:,2]][k]; rr=r[k]; q=np.concatenate([q+[o*2*np.pi*.045,0] for o in(-1,0,1)]); rr=np.tile(rr,3); GT,GZ=np.meshgrid(gt,gz,indexing='ij'); R0=griddata(q,rr,(GT*.045,GZ),'linear')
cs=np.cos(GT); back=s((cs+.35)/1.1); side=np.abs(np.sin(GT))**2
lo=1.246*(1-back)+1.238*back+.012*side; hi=1.286*(1-back)+1.328*back; free=(GZ>lo)&(GZ<hi); idx=-np.ones(GT.shape,int); id_=np.arange(nt*nz).reshape(nt,nz)
h=gz[1]-gz[0]; ht=.045*2*np.pi/nt; I=[];J=[];Vv=[];row=0
for i in range(nt):
    for j in range(1,nz-1):
        if not(free[i,j-1:j+2].any()): continue
        for a,b,v in((i,j-1,1),(i,j,-2),(i,j+1,1)): I.append(row);J.append(id_[a%nt,b]);Vv.append(v/h**2)
        row+=1
        for a,b,v in((i-1,j,1),(i,j,-2),(i+1,j,1)): I.append(row);J.append(id_[a%nt,b]);Vv.append(1.0*v/ht**2)
        row+=1
A=sp.csr_matrix((Vv,(I,J)),shape=(row,nt*nz)); fi=id_[free]; fx=id_[~free]; K=(A.T@A).tocsr(); x0=R0.ravel(); lam=3e-3*K.diagonal().max()*1e-2; X=x0.copy(); X[fi]=spsolve((K[fi][:,fi]+lam*sp.eye(len(fi))).tocsc(),-K[fi][:,fx]@x0[fx]+lam*x0[fi]); R1=X.reshape(nt,nz)
R1=(R1+np.roll(R1[::-1],1,0))/2; print('半径变化 毫米',((R1-R0).min()*1000).round(1),((R1-R0).max()*1000).round(1)); g2=np.r_[gt,np.pi]; wrap=lambda M:np.r_[M,M[:1]]; new=RG((g2,gz),wrap(R1),bounds_error=False)
# 头那截的旧半径只取头一侧（接缝以上），写成表
sm=(tag==5)[F].all(1); hs=np.r_[np.repeat(sm,25),tag==5]; hs=np.r_[hs,hs]; kh=k&hs; qh=np.concatenate([np.c_[th*.045,S[:,2]][kh]+[o*2*np.pi*.045,0] for o in(-1,0,1)]); z5=np.linspace(1.2700,1.3450,26); G5,Z5=np.meshgrid(np.linspace(-np.pi,np.pi,37),z5,indexing='ij'); Rh=np.tile(r[kh],3); Ro=griddata(qh,Rh,(G5*.045,Z5),'linear'); 
Rn=new((G5,np.minimum(Z5,gz[-1]))); hi5=1.286*(1-s((np.cos(G5)+.35)/1.1))+1.328*s((np.cos(G5)+.35)/1.1); tb=np.where(Z5<hi5+.003,Rn-Ro,0)
for row_ in tb:                                              # 接缝以下没有头的面：顺着往下延
    ok=np.where(~np.isnan(row_))[0]; j0=ok[0]; sl=(row_[j0]-row_[j0+2])/2; row_[:j0]=row_[j0]+sl*np.arange(j0,0,-1); row_[np.isnan(row_)]=0
tb=(tb+tb[::-1])/2
old=open(H+'/../参考/脖子位移.py',encoding='utf8').read().replace('形体3','形体4').replace('def 位移(P):','def _旧(P):')
txt=old+f"""
# 形体4 加的两段：① 肩胛带抬高 37 毫米，脖子从下往上渐渐压短（只动高低）；② 脖根顺着脖子接进肩背（只沿水平方向进出）
# 1.334（后）/1.291（前）以上、下巴和下颌都是 0。表 = 方向 37（正后为 0，-180 到 180 度）× 高 26，毫米，按抬过以后的坐标查
_高=(1.2700,1.3450,26); _轴=-.010; _抬高=.037
_表=np.array({np.round(tb*1000,2).reshape(-1).tolist()}).reshape(37,26)/1000
def _k(t): t=np.clip(t,0,1); return t*t*(3-2*t)
def _离(P): return 1-_k((np.hypot(P[:,0],P[:,1]-_轴)-.058)/.008)      # 离脖子远的不动
def _补(P):
    \"\"\"起点.blend 那一版（已经含 _旧）的头文件只加这一段\"\"\"
    P=np.asarray(P,float).reshape(-1,3); x,y,z=P.T; top=1.291+.043*np.clip((y+.055)/.075,0,1); dz=_抬高*(1-_k((z-1.205)/(top-1.205)))*_离(P); z=z+dz
    c=y-_轴; r=np.hypot(x,c)+1e-12; a=(np.arctan2(x,c)+np.pi)/(2*np.pi)*36; i=np.clip(a.astype(int),0,35); u=a-i; n=_高[2]-1
    b=np.clip((z-_高[0])/(_高[1]-_高[0])*n,0,n); j=np.clip(b.astype(int),0,n-1); v=b-j
    m=((_表[i,j]*(1-v)+_表[i,j+1]*v)*(1-u)+(_表[i+1,j]*(1-v)+_表[i+1,j+1]*v)*u)*_离(P)
    return np.stack([m*x/r,m*c/r,dz],1)
def 位移(P):
    P=np.asarray(P,float).reshape(-1,3); a=_旧(P); return a+_补(P+a)
"""
open(H+'/../脖子位移.py','w',encoding='utf8').write(txt); ns={}; exec(txt,ns); Q=P.copy(); hd=tag==5; hv=np.where(hd)[0]; assert hv.max()<len(org['P']); e=ns['_补'](org['P'][hv]); Q[hd]=org['P'][hv]+e
Pz=P.copy(); Pz[:,2]=zz; b=(tag==0)&(P[:,2]>gz[0])&(P[:,2]<1.31); bi=np.where(b)[0]; t=np.arctan2(P[bi,0],P[bi,1]-yc); r0=np.hypot(P[bi,0],P[bi,1]-yc); rn=new((t,np.clip(zz[bi],gz[0],gz[-1]))); r1=RG((g2,gz),wrap(R0),bounds_error=False)((t,P[bi,2])); near=(r0<.10)&np.isfinite(rn)&np.isfinite(r1); fade=抬._s((P[bi,2]-1.232)/.012)*(1-抬._s((r0-.058)/.026)); m=np.where(near,(rn-r1)*fade,0); Q[bi,2]+=np.where(near,dzz[bi]*fade,0); Q[bi,0]+=m*P[bi,0]/r0; Q[bi,1]+=m*(P[bi,1]-yc)/r0; Q[mid,0]=0
sv=np.where(hd)[0]; ch=np.linalg.norm(e,axis=1)>2e-5; print('头那截动',ch.sum(),'点 最多',(np.linalg.norm(e,axis=1).max()*1000).round(1),'高',org['P'][sv[ch],2].min().round(3),org['P'][sv[ch],2].max().round(3),'最前 y',P[sv[ch],1].min().round(3),'身体这边最多',(np.abs(m).max()*1000).round(1))
d['P']=Q; import 骨 as G; d['W'],d['t']=G.weights(Q,F,tag); np.savez(sys.argv[2],**d)
