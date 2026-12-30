# python 接脖.py 进.npz 出.npz   脖子当成绕中轴的一张"半径表"r(方向,高)，在头那截和身体之间一起解成最顺的面；头那截动的量写成函数，存进 脖子位移.py
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/../参考']
import numpy as np, scipy.sparse as sp; from scipy.sparse.linalg import spsolve; from scipy.interpolate import griddata,RegularGridInterpolator as RG
d=dict(np.load(sys.argv[1])); P,F,mi,tag=d['P'],d['F'],d['mi'],d['tag']; n=len(P); mid=np.abs(P[:,0])<1e-7; s=lambda t:(lambda u:u*u*(3-2*u))(np.clip(t,0,1)); yc=-.010
nt=72; gt=np.linspace(-np.pi,np.pi,nt+1)[:-1]; gz=np.arange(1.195,1.3451,.0025); nz=len(gz)       # 方向 0 = 正后
u=(np.arange(5)+.5)/5; U,V=np.meshgrid(u,u); U,V=U.ravel(),V.ravel(); c=P[F]; S=(c[:,0,None]*((1-U)*(1-V))[None,:,None]+c[:,1,None]*(U*(1-V))[None,:,None]+c[:,2,None]*(U*V)[None,:,None]+c[:,3,None]*((1-U)*V)[None,:,None]).reshape(-1,3); S=np.r_[S,P]; S=np.r_[S,S*[-1,1,1]]
r=np.hypot(S[:,0],S[:,1]-yc); th=np.arctan2(S[:,0],S[:,1]-yc); k=(S[:,2]>1.18)&(S[:,2]<1.36)&(r<np.where(S[:,2]>1.24,.062,.125)); q=np.c_[th*.045,S[:,2]][k]; rr=r[k]; q=np.concatenate([q+[o*2*np.pi*.045,0] for o in(-1,0,1)]); rr=np.tile(rr,3); GT,GZ=np.meshgrid(gt,gz,indexing='ij'); R0=griddata(q,rr,(GT*.045,GZ),'linear')
cs=np.cos(GT); back=s((cs+.35)/1.1); side=np.abs(np.sin(GT))**2
lo=1.226*(1-back)+1.207*back+.010*side; hi=1.283*(1-back)+1.326*back; free=(GZ>lo)&(GZ<hi); idx=-np.ones(GT.shape,int); id_=np.arange(nt*nz).reshape(nt,nz)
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
sm=(tag==5)[F].all(1); hs=np.r_[np.repeat(sm,25),tag==5]; hs=np.r_[hs,hs]; kh=k&hs; qh=np.concatenate([np.c_[th*.045,S[:,2]][kh]+[o*2*np.pi*.045,0] for o in(-1,0,1)]); z5=np.linspace(1.2658,1.3458,17); G5,Z5=np.meshgrid(np.linspace(-np.pi,np.pi,37),z5,indexing='ij'); Rh=np.tile(r[kh],3); Ro=griddata(qh,Rh,(G5*.045,Z5),'linear'); Ro=np.where(np.isnan(Ro),griddata(qh,Rh,(G5*.045,Z5),'nearest'),Ro)
Rn=new((G5,np.minimum(Z5,gz[-1]))); hi5=1.283*(1-s((np.cos(G5)+.35)/1.1))+1.326*s((np.cos(G5)+.35)/1.1); tb=np.where(Z5<hi5+.003,Rn-Ro,0); tb=(tb+tb[::-1])/2; tb=np.nan_to_num(tb)
old=open(H+'/../参考/脖子位移.py',encoding='utf8').read().replace('形体3','形体4').replace('def 位移(P):','def _旧(P):')
txt=old+f"""
# 形体4 加的一段：脖根顺着脖子接进肩背（后颈往后放出，两侧顺着斜方肌下去）。只沿水平方向进出。表 = 方向 37（正后为 0，-180 到 180 度）× 高 17，毫米
# 头那截以外（接缝 z 1.2658 以下）取接缝处的值；1.326（后）/1.283（前）以上、下巴和下颌都是 0
_高=(1.2658,1.3458,17); _轴=-.010
_表=np.array({np.round(tb*1000,2).reshape(-1).tolist()}).reshape(37,17)/1000
def _新(P):
    P=np.asarray(P,float).reshape(-1,3); x,y,z=P.T; c=y-_轴; r=np.hypot(x,c)+1e-12; a=(np.arctan2(x,c)+np.pi)/(2*np.pi)*36; i=np.clip(a.astype(int),0,35); u=a-i
    b=np.clip((z-_高[0])/(_高[1]-_高[0])*16,0,16); j=np.clip(b.astype(int),0,15); v=b-j
    m=(_表[i,j]*(1-v)+_表[i,j+1]*v)*(1-u)+(_表[i+1,j]*(1-v)+_表[i+1,j+1]*v)*u; m=m*(1-_s((r-.058)/.008))
    return np.stack([m*x/r,m*c/r,0*z],1)
def 位移(P):
    P=np.asarray(P,float).reshape(-1,3); a=_旧(P); return a+_新(P+a)
"""
open(H+'/../脖子位移.py','w',encoding='utf8').write(txt); ns={}; exec(txt,ns); Q=P.copy(); hd=tag==5; e=ns['_新'](P[hd]); Q[hd]+=e
b=(tag==0)&(P[:,2]>gz[0])&(P[:,2]<1.275); bi=np.where(b)[0]; t=np.arctan2(P[bi,0],P[bi,1]-yc); r0=np.hypot(P[bi,0],P[bi,1]-yc); m=new((t,P[bi,2]))-RG((g2,gz),wrap(R0),bounds_error=False)((t,P[bi,2])); m=np.nan_to_num(m); near=r0<np.where(P[bi,2]>1.24,.07,.12); m*=near; Q[bi,0]+=m*P[bi,0]/r0; Q[bi,1]+=m*(P[bi,1]-yc)/r0; Q[mid,0]=0
sv=np.where(hd)[0]; ch=np.linalg.norm(e,axis=1)>2e-5; print('头那截动',ch.sum(),'点 最多',(np.linalg.norm(e,axis=1).max()*1000).round(1),'高',P[sv[ch],2].min().round(3),P[sv[ch],2].max().round(3),'最前 y',P[sv[ch],1].min().round(3),'身体这边最多',(np.abs(m).max()*1000).round(1))
d['P']=Q; import 骨 as G; d['W'],d['t']=G.weights(Q,F,tag); np.savez(sys.argv[2],**d)
