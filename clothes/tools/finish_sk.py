# 裙片收尾：离身体不足 6 毫米的地方推开，左右不强求对称。-- 裙模拟名
import sys; sys.path.insert(0,'G:/Firelily_game/model3d/clothes/tools'); from lib import *; import skirt as sk
n=args()[0]; clear(); T=tree(body((1,8,5,4))); d=np.load(R+f'tmp/{n}.npz'); P=d['P'].copy(); W=len(P)//(sk.NR+1); I=np.arange(len(P)).reshape(-1,W)
for it in range(14):
    D,N=sdist(T,P); q=np.maximum(0,.0063-np.abs(D))[I]; 
    if q.max()<2e-5: break
    e=q.copy()
    for _ in range(4): e=np.maximum.reduce([e,np.roll(e,1,1)*.9,np.roll(e,-1,1)*.9,np.r_[e[1:],e[-1:]]*.95,np.r_[e[:1],e[:-1]]*.95])
    for _ in range(4): e=.5*e+.25*(np.roll(e,1,1)+np.roll(e,-1,1)); e[1:-1]=.5*e[1:-1]+.25*(e[2:]+e[:-2])
    e=np.maximum(e,q); e[0]=0; R_=P[I]-np.array((0,-.03,0)); R_[...,2]=0; R_/=np.linalg.norm(R_,axis=-1)[...,None]; P[I]+=R_*e[...,None]
h=P[I[-1],2]; m=20; k_=np.convolve(np.r_[h[-m:],h,h[:m]],np.ones(2*m+1)/(2*m+1),'valid'); d_=np.clip(h,k_-.0022,k_+.0030)-h; rw=np.clip((np.arange(len(I))/(len(I)-1)-.70)/.30,0,1)**1.5; P[I,2]+=rw[:,None]*d_[None]      # 摆边收齐：不许有一角垂下来露在外面
D,_=sdist(T,P); h=P[I[-1]]; g=np.radians(12); print('收尾：裙离身体最近 %.1f mm 摆宽 %.0f 转12度 %.0f 摆高 %.3f..%.3f'%(np.abs(D).min()*1e3,np.ptp(h[:,0])*1e3,np.ptp(h[:,0]*np.cos(g)+h[:,1]*np.sin(g))*1e3,h[:,2].min(),h[:,2].max())); np.savez(R+f'tmp/{n}_m.npz',P=P,F=d['F'])
