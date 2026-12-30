# 在身体网格里自动找腕口、踝口的 16 边环（只看走线，不靠点号）
import numpy as np
from collections import defaultdict
def rings(F,P):
    """所有 16 点的闭合环线（每点四条边），只要她左边的"""
    nb=defaultdict(set); EF=defaultdict(list)
    for i,f in enumerate(F):
        for a,b in zip(f,f[1:]+f[:1]): nb[a].add(b); nb[b].add(a); EF[(min(a,b),max(a,b))].append(i)
    def walk(a,b):
        L=[a,b]
        while len(L)<=16:
            p,c=L[-2:]; fs=EF[(min(p,c),max(p,c))]; s={v for i in fs for v in F[i]}
            if len(nb[c])==4 and len(fs)==2: m=[x for x in nb[c] if x not in s]
            else: m=[x for x in nb[c] if x!=p and len(EF[(min(x,c),max(x,c))])==1] if len(fs)==1 else []      # 开口边也能走
            if len(m)!=1: return None
            if m[0]==a: return L if len(L)==16 else None
            L.append(m[0])
        return None
    seen=set(); R=[]
    for a in list(nb):
        if P[a][0]<=1e-5: continue
        for b in nb[a]:
            if (min(a,b),max(a,b)) in seen: continue
            L=walk(a,b)
            if L and min(P[v][0] for v in L)>1e-5: R.append(L); seen|={(min(x,y),max(x,y)) for x,y in zip(L,L[1:]+L[:1])}
    return R,nb
def chains(F,P):
    """相邻的环串成一串：一条胳膊、一条腿各一串，从近端排到远端"""
    R,nb=rings(F,P); own=defaultdict(set); [own[v].add(i) for i,L in enumerate(R) for v in L]; ad=defaultdict(set)
    for i,L in enumerate(R):
        c=defaultdict(int)
        for v in L:
            for x in nb[v]:
                for j in own[x]-{i}: c[j]+=1
        ad[i]={j for j,k in c.items() if k>=16}
    left=set(range(len(R))); C=[]
    while left:
        s=[left.pop()]; k=0
        while k<len(s):
            for j in ad[s[k]]&left: left.discard(j); s.append(j)
            k+=1
        ends=[i for i in s if len(ad[i])<=1] or s[:1]; cur=max(ends,key=lambda i:P[R[i]][:,2].mean()); o=[cur]
        while True:
            n=[j for j in ad[o[-1]] if j not in o]
            if not n: break
            o.append(n[0])
        C.append([R[i] for i in o])
    return sorted(C,key=len,reverse=True),nb
