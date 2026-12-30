import sys,numpy as np; sys.path.insert(0,'G:/Firelily_game/model3d/body3/形体3/工具'); import 找口
S,E,Wj=np.array([.106,.007,1.203]),np.array([.195,.013,.988]),np.array([.290,-.034,.810])
def 环(P,F):
    F=[list(map(int,f)) for f in F]; C,nb=找口.chains(F,P); arm=max(C[:2],key=lambda c:P[c[-1]][:,2].mean()); R=[list(r) for r in arm]; prev=set(R[-2]); cur=set(R[-1])
    for _ in range(7):
        nx={x for v in cur for x in nb[v]}-cur-prev; prev,cur=cur,nx; R.append(sorted(nx))
    return R,nb
def frames(P,R):
    C=np.array([P[r].mean(0) for r in R]); T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; fr=np.array([0,-1,0.])+T*T[:,1:2]; fr/=np.linalg.norm(fr,axis=1)[:,None]; ou=np.cross(fr,T); ou*=np.sign(ou[:,:1]); return C,T,ou,fr
if __name__=='__main__':
    d=np.load(sys.argv[1]); P,F=d['P'],d['F']; R,nb=环(P,F); C,T,ou,fr=frames(P,R); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]
    for i,r in enumerate(R):
        q=P[r]-C[i]; a,b=q@ou[i],q@fr[i]; print(i,len(r),'s%4.0f'%(s[i]*1000),'z%.3f'%C[i,2],'宽%5.1f 厚%5.1f'%(np.ptp(a)*1000,np.ptp(b)*1000),'外%5.1f 内%5.1f 前%5.1f 后%5.1f'%(a.max()*1000,-a.min()*1000,b.max()*1000,-b.min()*1000),'手权重%.2f'%d['hand'][r].mean())
