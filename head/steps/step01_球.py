# 步 1（60–270 秒）：方块细分两次成球，正面缩放到头的大小
from lib import *
V=np.array([[x,y,z] for x in(-1,1) for y in(-1,1) for z in(-1,1)],float); Q=[[0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]]
for _ in range(2): V,Q=cc.subdiv(Q,V)
V/=np.linalg.norm(V,axis=1,keepdims=True)
Q=[q for q in Q if V[q,0].mean()>0]; u=sorted({i for q in Q for i in q}); m={i:k for k,i in enumerate(u)}; Q=[[m[i] for i in q] for q in Q]; V=V[u]; V[np.abs(V[:,0])<1e-9,0]=0
P=V*np.array([163,163,172])+np.array([0,30,255.]); Q=cage.orient(Q,P); n=['s%d'%i for i in range(len(P))]
if __name__=='__main__': finish('step01','球',n,P,Q,[60,150,240],['q0','q3'])
