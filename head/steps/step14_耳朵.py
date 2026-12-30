# 步 14（5670–6100 秒）：从头侧耳根那圈往外长，做外廓、耳沟、对耳轮、耳甲、耳垂
from lib import *
import parts
import importlib.util as iu; s=iu.spec_from_file_location('s10','steps/step10_收尾.py'); s10=iu.module_from_spec(s); s.loader.exec_module(s10)
A,n,P,F,c=s10.dense(True)
# 耳朵的点是"面上的点"：先把低面耳朵按原位取回密网格，再加起伏，最后反推几次让曲面经过这些点
ln,lP,lF,_=A; ears=('q','k','o','ie','ve','ae','ye','yc'); isl=lambda x:any(x.startswith(t) and x[len(t):len(t)+1].isdigit() or x in('yca','ycb') for t in ears)
S1=cc.Surf(len(ln),lF,A[3],1); C=lP.copy(); k=np.array([isl(x) for x in ln])
for _ in range(4): C[k]+=.8*(lP-S1.pos(C)[:len(ln)])[k]
D=densify(ln,C,lF,A[3]); d=dict(zip(D[0],D[1])); ear=np.array([any(isl(t) for t in x.replace('F:','').replace('|','/').split('/')) for x in n]); P=np.array([d[x] if e else p for x,p,e in zip(n,P,ear)])
P=parts.ear_detail(n,P); Q=P.copy(); S2=cc.Surf(len(n),F,c,1)
for _ in range(7): Q[ear]+=.7*(P-S2.pos(Q)[:len(n)])[ear]
P=Q; lP=C; solve.save('steps/low.npz',ln,lP,lF,2); print('低面 整头',2*len(lF))
finish('step14','耳朵',n,P,F,[5760,5850,5940,6030],['q0','q3','q1','p3'],sub=1)
