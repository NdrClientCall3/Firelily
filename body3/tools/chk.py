# 面朝向一致性、流形检查、朝外检查
import sys,numpy as np
d=np.load(sys.argv[1]); F=d['F']; P=d['P']; from collections import Counter
E=Counter(); 
for f in F:
    for a,b in zip(f,np.roll(f,-1)): E[(a,b)]+=1
bad=[e for e,c in E.items() if c>1]; print('同向重边',len(bad)); 
und=Counter(tuple(sorted(e)) for e in E); print('边共享数',Counter(und.values()))
for e in bad[:12]: print(e,P[e[0]].round(3),P[e[1]].round(3))
v=0
for f in F:
    q=P[f]; v+=np.dot(q[0],np.cross(q[1],q[2]))+np.dot(q[0],np.cross(q[2],q[3]))
print('体积符号',v/6)
