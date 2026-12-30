# Catmull-Clark 细分的线性算子（和 Blender 细分修改器一致：边界按平滑曲线），以及镜像
import numpy as np
def edges_of(F):
    E={}; 
    for fi,f in enumerate(F):
        for a,b in zip(f,f[1:]+f[:1]):
            E.setdefault((min(a,b),max(a,b)),[]).append(fi)
    return E
def subdiv(F,S):
    """S: 每个顶点的行向量（位置或系数，形状 n×k）。返回细分后的 (S,F)；顺序：原点、边点、面点"""
    n=S.shape[0]; E=edges_of(F); ek=np.array(list(E)); eid={tuple(e):i for i,e in enumerate(ek.tolist())}; ne=len(ek)
    fp=np.array([S[f].mean(0) for f in F]) if any(len(f)!=4 for f in F) else S[np.array(F)].mean(1)
    ef=np.array([[f[0],f[1] if len(f)>1 else -1] for f in E.values()]); b=ef[:,1]<0
    mid=(S[ek[:,0]]+S[ek[:,1]])/2; ep=mid.copy(); ep[~b]=mid[~b]/2+(fp[ef[~b,0]]+fp[ef[~b,1]])/4
    k=np.zeros(n); q=np.zeros_like(S); r=np.zeros_like(S)
    fl=np.concatenate([np.array(f) for f in F]); fi=np.concatenate([np.full(len(f),i) for i,f in enumerate(F)]); np.add.at(k,fl,1); np.add.at(q,fl,fp[fi])
    for c in(0,1): np.add.at(r,ek[:,c],mid)
    kk=np.maximum(k,1)[:,None]; q=q/kk; r=r/kk; vp=(q+2*r+(kk-3)*S)/kk
    bs=np.zeros_like(S); isb=np.zeros(n,bool)
    for c in(0,1): np.add.at(bs,ek[b,c],S[ek[b,1-c]]); isb[ek[b,c]]=True
    vp[isb]=.75*S[isb]+.125*bs[isb]
    G=[]
    for i,f in enumerate(F):
        L=len(f)
        for t in range(L):
            a,c,p=f[t],f[(t+1)%L],f[t-1]; G.append([a,n+eid[(min(a,c),max(a,c))],n+ne+i,n+eid[(min(a,p),max(a,p))]])
    return np.concatenate([vp,ep,fp]),G
def mirror(n,F,center):
    """半边 -> 整头。返回 idx(整头点->半边点), sign(±1), 面。center: 在中线上的半边点集合"""
    c=set(center); idx=list(range(n)); sg=[0 if i in c else 1 for i in range(n)]; mp={}
    for i in range(n):
        if i in c: mp[i]=i
        else: mp[i]=len(idx); idx.append(i); sg.append(-1)
    G=[list(f) for f in F]+[[mp[v] for v in f[::-1]] for f in F]
    return np.array(idx),np.array(sg,float),G,mp
class Surf:
    """半边控制点 -> 整头细分曲面。Px/Pyz 是半边点到细分点的线性矩阵"""
    def __init__(s,n,F,center,levels=2):
        idx,sg,G,mp=mirror(n,F,center); N=len(idx)
        Cx=np.zeros((N,n)); Cx[np.arange(N),idx]=sg; Cy=np.zeros((N,n)); Cy[np.arange(N),idx]=1
        s.n=n; s.F0=G; s.N0=N; s.idx=idx; s.mp=mp
        A=Cx;B=Cy
        for _ in range(levels): A2,_g=subdiv(G,A); B,G=subdiv(G,B); A=A2
        s.F=np.array(G); s.Mx=A; s.My=B
        # 极限位置（控制点落到曲面上的位置），用两级细分后的点再做一次极限权重近似：直接再细分两次太大，够用
        E=edges_of(G); s.E=np.array(list(E)); s.EF=[E[tuple(e)] for e in s.E]
        s.ef=np.array([[f[0],f[1] if len(f)>1 else -1] for f in s.EF])
    def pos(s,P): return np.stack([s.Mx@P[:,0],s.My@P[:,1],s.My@P[:,2]],1)
    def fnormal(s,V):
        a,b,c,d=[V[s.F[:,i]] for i in range(4)]; return np.cross(c-a,d-b)
