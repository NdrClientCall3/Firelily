# 画在布上的细线：贴面的扁条，两头渐细。等值线、裙褶线、包边线都用它
import numpy as np
from collections import defaultdict
def unit(v): return v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
def boundary_dist(P,F,pick):
    """每点到边界的距离；pick(点坐标 (n,3)) 选要哪些边界"""
    c=defaultdict(int)
    for f in F:
        for a,b in zip(f,np.roll(f,-1)): c[(min(a,b),max(a,b))]+=1
    E=np.array([k for k,v in c.items() if v==1]); E=E[pick(P[E].mean(1))]; a,b=P[E[:,0]],P[E[:,1]]; ab=b-a; L=(ab*ab).sum(1)+1e-15; d=np.empty(len(P))
    for i,p in enumerate(P): t=np.clip(((p-a)*ab).sum(1)/L,0,1); d[i]=np.linalg.norm(p-a-ab*t[:,None],axis=1).min()
    return d
def iso(P,F,d,v):
    """场 d 的等值线，返回若干条闭合或不闭合的折线（点、法线、朝值变大的方向）"""
    seg=defaultdict(list); pt={}
    for f in F:
        q=[]
        for a,b in zip(f,np.roll(f,-1)):
            if (d[a]<v)!=(d[b]<v):
                k=(min(a,b),max(a,b)); t=(v-d[k[0]])/(d[k[1]]-d[k[0]]); pt[k]=P[k[0]]*(1-t)+P[k[1]]*t; q.append(k)
        if len(q)==2: seg[q[0]].append(q[1]); seg[q[1]].append(q[0])
    out=[]; seen=set()
    for s in sorted(seg,key=lambda k:len(seg[k])):
        if s in seen: continue
        L=[s]; seen.add(s)
        while True:
            n=[k for k in seg[L[-1]] if k not in seen]
            if not n: break
            L.append(n[0]); seen.add(n[0])
        if len(L)>6: out.append((np.array([pt[k] for k in L]),L[0] in seg[L[-1]]))
    return out
def ribbon(C,N,w,closed=False,taper=.18,lift=.0012,n=None):
    """C 折线、N 每点法线；w 宽（米）。返回 点、面"""
    if closed: C=np.r_[C,C[:1]]; N=np.r_[N,N[:1]]
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; n=n or max(8,int(s[-1]/.004)); u=np.linspace(0,s[-1],n+1); u=u[:-1] if closed else u; C=np.stack([np.interp(u,s,C[:,k]) for k in range(3)],1); N=unit(np.stack([np.interp(u,s,N[:,k]) for k in range(3)],1))
    for _ in range(3):
        if closed: C=.5*C+.25*(np.roll(C,1,0)+np.roll(C,-1,0))
        else: C[1:-1]=.5*C[1:-1]+.25*(C[2:]+C[:-2])
    t=unit(np.roll(C,-1,0)-np.roll(C,1,0)) if closed else unit(np.gradient(C,axis=0)); b=unit(np.cross(N,t)); q=u/s[-1]; ww=np.full(len(u),w/2) if closed else w/2*np.clip(np.minimum(q,1-q)/taper,0,1)**.7+1e-5; X=C+N*lift; m=len(X); P=np.concatenate([X-b*ww[:,None],X+b*ww[:,None]]); i=np.arange(m); j=(i+1)%m
    if not closed: i,j=i[:-1],j[:-1]
    return P,np.stack([i,j,j+m,i+m],1),np.r_[N,N]
def merge(L):
    P=[];F=[];N=[];n=0
    for p,f,nn in L: P.append(p); F.append(f+n); N.append(nn); n+=len(p)
    return np.concatenate(P),np.concatenate(F),np.concatenate(N)
