# 步 10（3270–4020 秒）+ 口腔（5470–5670）：眼口边加厚度、双眼皮折、合嘴、口腔；素头定稿
from lib import *
import parts
e=lambda a,b:'|'.join(sorted((a,b)))
def close_lips(T):
    """上下唇缘合拢：对应点取中，下唇略退后"""
    U=['m0u',e('m0u','m00'),'m00',e('m00','m01'),'m01',e('m01','m02'),'m02',e('m02','m03')]; L=['m0w',e('m0w','m06'),'m06',e('m06','m05'),'m05',e('m05','m04'),'m04',e('m04','m03')]
    for a,b in zip(U,L):
        z=T[a][2]*.55+T[b][2]*.45; f=max(T[a][1],T[b][1]); T[a]=np.array([T[a][0],f+.5,z-1.0]); T[b]=np.array([T[a][0],f-1.2,z+1.1])
def lid(T):
    """双眼皮：折线压进去一点，折线和眼缘之间微微鼓"""
    for i,w in ((1,.5),(2,1),(3,1.1),(4,1),(5,.6)):               # 上眼皮再平、再压下来一点
        T['l%d'%i]=T['l%d'%i]-np.array([0,0,1.6*w])
        if i<5: m=e('l%d'%i,'l%d'%(i+1)); T[m]=T[m]-np.array([0,0,1.6*w])
    for i,w in ((1,.6),(2,1),(3,1),(4,1),(5,.7)):
        d='d%d'%i; T[d]=T[d]+np.array([0,-1.5*w,.3]); m=e(d,'l%d'%i); T[m]=T[m]+np.array([0,.9*w,0])
        if i<5: d2='d%d'%(i+1); m=e(d,d2); T[m]=T[m]+np.array([0,-1.5*w,.3]); q='F:'+'/'.join(sorted((d,d2,'l%d'%i,'l%d'%(i+1)))); T[q]=T[q]+np.array([0,.9*w,0])
R=parts.RING; Rk=[]
for i,k in enumerate(R):
    Rk.append((k,))
    if i<8: Rk.append((k,R[i+1]))
gm=lambda p,k:p+k[0] if len(k)==1 else e(p+k[0],p+k[1])
E12=[(i,) if h==0 else (i,(i+1)%12) for i in range(12) for h in(0,1)]
gl=lambda p,k:p+str(k[0]) if len(k)==1 else e(p+str(k[0]),p+str(k[1]))
def dense(ear_on):
    ln,lP,_,_=load('steps/step07.npz'); n9,P9,_,_=load('steps/step09.npz'); D9=dict(zip(n9,P9))
    lp=np.array([D9.get(x,p) for x,p in zip(ln,lP)])              # 低面点取精调后的位置，厚度从这里长
    A=parts.build(ln,lp,ear_on=ear_on); n,P,F,c=densify(*A)
    T={x:(D9[x].copy() if x in D9 else p.copy()) for x,p in zip(n,P)}
    lid(T); close_lips(T)
    for j,k in enumerate(Rk):                                     # 口腔前两圈跟着唇缘
        b=T[gm('m0',k)]; s=1 if j<7 else -1 if j>9 else 0; T[gm('p1',k)]=b+np.array([0,-3.5,0]); T[gm('p2',k)]=np.array([b[0]*1.03,b[1]-10,b[2]+s*1.2])
    for k in E12: b=T[gl('l',k)]; T[gl('h',k)]=b+np.array([0,-1.6,0]); T[gl('g',k)]=b+np.array([(b[0]-86)*.03,-9,(b[2]-162)*.05])
    return A,n,np.array([T[x] for x in n]),F,c
if __name__=='__main__':
    A,n,P,F,c=dense(False); finish('step10','收尾',n,P,F,[3270,3390,3990,4020],['q0','q3','q1','q2'],sub=1)
