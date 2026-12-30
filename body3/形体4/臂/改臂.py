# python 改臂.py 原.npz 新.npz   每圈四个方向的半径（毫米，控制网）改成下表；肘处骨线折一点。只动 7–26 圈
import sys,numpy as np; from 量 import 环,frames,S,E,Wj
表=np.array([[float(v) for v in l.split()] for l in '''
8 30.9 31.4 33.3 33.5
9 29.8 30.2 32.2 32.4
10 28.5 28.8 30.6 31.2
11 27.0 27.0 28.9 30.3
12 26.0 25.6 27.3 29.8
13 26.9 25.5 26.8 31.6
14 27.5 26.4 27.9 28.2
15 27.9 27.2 28.8 27.6
16 27.3 27.2 28.8 27.1
17 26.0 26.3 28.1 26.8
18 24.2 24.5 26.5 25.8
19 22.8 22.9 25.1 24.8
20 21.4 21.3 24.0 23.7
21 20.1 20.0 23.6 22.6
22 18.9 19.2 23.7 21.4
23 18.1 19.1 25.0 20.8
24 17.8 19.8 27.2 20.9
25 17.9 21.3 29.8 21.7
26 18.3 23.0 32.0 23.6'''.strip().splitlines()])
嘴={12:2.6,13:5.6,14:2.4}
def 改(P,F):
    R,nb=环(P,F); C,T,ou,fr=frames(P,R); Q=P.copy(); n=len(P)
    for k,o,i,f,b in 表:
        k=int(k); r=np.array(R[k]); q=P[r]-C[k]; a,c,t=q@ou[k],q@fr[k],q@T[k]; ro,ri,rf,rb=o/a.max()/1e3,i/-a.min()/1e3,f/c.max()/1e3,b/-c.min()/1e3; ua,uc=a/np.abs(a).max(),c/np.abs(c).max()
        a2=a*((ro+ri)/2+(ro-ri)/2*ua); c2=c*((rf+rb)/2+(rf-rb)/2*uc)
        if k in 嘴: c2-=np.where(c<0,嘴[k]/1e3*np.exp(-(a/.0120)**2),0)      # 鹰嘴：肘后正中一点骨点，弯肘时外侧才有尖
        移=np.zeros(3)
        if k<20: J=np.exp(-.5*((np.linalg.norm(C[k]-E))/.030)**2); L=E-C[k]; 移=(L-(L@T[k])*T[k])*.55*J                    # 骨线在肘处折得实一点
        Q[r]=C[k]+移+np.outer(a2,ou[k])+np.outer(c2,fr[k])+np.outer(t,T[k])
    # 腕口到手掌根揉顺：接缝那几圈和不动的手掌连成一个面（正反各一次，不缩水）
    wt=np.zeros(n)
    for k,w in((21,.25),(22,.55),(23,1),(24,1),(25,1),(26,1),(27,.6)): wt[list(R[k])]=w
    v=np.where(wt>0)[0]; nbv=[np.array(sorted(nb[i])) for i in v]
    for it in range(45):
        for lam in(.5,-.50):
            m=np.array([Q[a].mean(0) for a in nbv]); Q[v]+=lam*wt[v][:,None]*(m-Q[v])
    return Q,R
if __name__=='__main__':
    d=dict(np.load(sys.argv[1])); P=d['P']; Q,R=改(P,d['F']); mv=np.linalg.norm(Q-P,axis=1); L=d['细线']; D=np.linalg.norm(L[:,None]-P[None],axis=2); i=np.argsort(D,1)[:,:6]; w=1/(np.take_along_axis(D,i,1)+1e-5)**2; w/=w.sum(1)[:,None]; d['细线']=L+((Q-P)[i]*w[...,None]).sum(1)
    ok={v for r in R[8:28] for v in r}; print('动',(mv>1e-9).sum(),'点，最多毫米',(mv.max()*1000).round(1),'只在允许的圈里',set(np.where(mv>1e-9)[0])<=ok,'细线最多动',(np.abs(d['细线']-L).max()*1000).round(2)); d['P']=Q; np.savez(sys.argv[2],**d)
