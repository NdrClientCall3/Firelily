import sys,numpy as np
from collections import defaultdict
for fn in sys.argv[1:]:
    d=np.load(fn); P,F,tag,mi=d['P'],d['F'],d['tag'],d['mi']; q=P[F]; N=np.cross(q[:,2]-q[:,0],q[:,3]-q[:,1]); N/=np.linalg.norm(N,axis=1)[:,None]
    E=defaultdict(list)
    for i,f in enumerate(F):
        for a,b in zip(f,np.roll(f,-1)): E[(min(a,b),max(a,b))].append(i)
    head=np.isin(mi,(0,1,2,3)); R=[]
    for (a,b),fs in E.items():
        if len(fs)==2 and P[[a,b],2].min()>1.19 and P[[a,b],2].max()<1.34 and np.abs(P[[a,b],0]).max()<.075:
            an=np.degrees(np.arccos(np.clip(N[fs[0]]@N[fs[1]],-1,1))); R.append((an,head[fs[0]]!=head[fs[1]],((P[a]+P[b])/2).round(3).tolist(),(int(tag[a]),int(tag[b]))))
    s=[r for r in R if r[1]]; print(fn[-12:],'接缝边',len(s),'z',min(r[2][2] for r in s),max(r[2][2] for r in s),'夹角 最大/平均',round(max(r[0] for r in s),1),round(np.mean([r[0] for r in s]),1))
    for r in sorted(R,key=lambda r:-r[0])[:14]: print('  ',round(r[0],1),r[1:])
sv=np.unique(F[mi<4]); z=P[sv]; k=(z[:,2]<1.32); print('头材质低处点',k.sum(),'最低',z[:,2].min())
# 中线剖面
for s,nm in((-1,'前'),(1,'后')):
    m=[v for v in range(len(P)) if abs(P[v,0])<1e-6 and 1.15<P[v,2]<1.36 and (P[v,1]-.0)*s>0]; m.sort(key=lambda v:P[v,2]); print(nm,[(int(tag[v]),round(P[v,1]*1000,1),round(P[v,2]*1000)) for v in m])
