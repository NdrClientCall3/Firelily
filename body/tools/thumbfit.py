# 解拇指角度：握拳/比食指压在手指外面，捏合指腹相对。结果写 tmp/thumb.json
import sys,json,numpy as np; sys.path.insert(0,'tools'); from pose import *; import handpose as H
from scipy.optimize import minimize
FN=['ix','md','rg','lt']; Rf=dict(ix=.0067,md=.0069,rg=.0065,lt=.0057); LOC=np.stack([D,Wr,Nn])
def segs(M,f): 
    o=[]
    for k in(1,2,3):
        b=BN.index(f+'%dL'%k); e=R['tail'][b]*(1 if k<3 else .82)+R['head'][b]*(0 if k<3 else .18); o.append(((M[b]@np.r_[R['head'][b],1])[:3],(M[b]@np.r_[e,1])[:3]))
    return o
def dseg(a,b,c,d,n=7):
    u=np.linspace(0,1,n)[:,None]; p=a+(b-a)*u; q=c+(d-c)*u; return np.sqrt(((p[:,None]-q[None])**2).sum(-1)).min()
def pad(M,f,r): 
    b=BN.index(f+'3L'); c=(M[b]@np.r_[R['head'][b]*.45+R['tail'][b]*.55,1])[:3]; k=list(R['axn']).index(f+'3L'); t=R['tail'][b]-R['head'][b]; t/=np.linalg.norm(t); n=np.cross(R['axv'][k],t); n=M[b][:3,:3]@n; return c+n*r,n,c          # n 指腹朝向
def pose_of(x,base): p=dict(base); p['th1L']=[(D,x[0]),(Nn,x[1]),(Wr,x[2])]; p['th2L']=flex('th2L',x[3]); p['th3L']=flex('th3L',x[4]); return p
OUT={}; TB=[BN.index('th%dL'%k) for k in(1,2,3)]
def mth(p,M0):                                                                      # 手不动时只有拇指三节在动
    M=M0.copy(); A=np.eye(4)
    for b,k in zip(('th1L','th2L','th3L'),TB):
        L=np.eye(4)
        for a,t in(p[b] if isinstance(p[b],list) else [p[b]]): q=np.eye(4); q[:3,:3]=rot(a,t); L=L@q
        h=np.eye(4); h[:3,3]=R['head'][k]; hi=np.eye(4); hi[:3,3]=-R['head'][k]; A=A@h@L@hi; M[k]=A
    return M
for n,kind in(('握拳','拳'),('比食指','指'),('捏合','捏'),('半握','半')):
    if n!=sys.argv[1]: continue
    base=H.POSE[n]; M0=mats(base); FS={f:segs(M0,f) for f in FN}
    def loss(x,full=False):
        M=mth(pose_of(x,base),M0); T=segs(M,'th'); L=0; mind=9
        for f in FN:
            for i,(a,b) in enumerate(FS[f]):
                for j,(c,d) in enumerate(T):
                    if j==0 and f!='ix': continue
                    if kind=='捏' and f=='ix' and i==2 and j==2: continue
                    s=dseg(a,b,c,d)-(Rf[f]+(.0070 if j else .0088)-.0002); mind=min(mind,s); L+=(min(0,s-.0006)*1e3)**2*(4 if j else .7)
        pp,pn,pc=pad(M,'th',.0062)
        if kind=='拳': a,b=FS['md'][1]; tg=(a*.55+b*.45)-Nn*.0125+Wr*.002; L+=((pc-tg)*1e3@((pc-tg)*1e3))*.5+30*(1-pn@Nn)
        elif kind=='指': a,b=FS['md'][1]; tg=(a*.6+b*.4)-Nn*.0125-Wr*.002; L+=((pc-tg)*1e3@((pc-tg)*1e3))*.5+30*(1-pn@Nn)
        elif kind=='捏': q,qn,qc=pad(M0,'ix',.0056); L+=((pp-q)*1e3@((pp-q)*1e3))*3+40*(1+pn@qn)
        else: q,qn,qc=pad(M0,'ix',.0056); g=pp-q-(-D*.020+Wr*.004); L+=(g*1e3@(g*1e3))*.3+15*(1+pn@qn)
        L+=.004*(x[0]**2+x[1]**2+x[2]**2)+.02*(max(0,-x[3]-5)**2+max(0,-x[4]-5)**2+max(0,x[3]-45)**2+max(0,x[4]-60)**2)+.05*max(0,np.linalg.norm(x[:3])-55)**2
        return (L,mind,np.linalg.norm(pp-pad(M0,'ix',.0056)[0])*1e3) if full else L
    best=None
    for s0 in([30*H.s1,0,0,20,20],[40*H.s1,10,20,30,30],[40*H.s1,-10,-20,30,30],[10*H.s1,20,-30,10,40],[20*H.s1,-20,30,10,40]):
        r=minimize(loss,s0,method='Nelder-Mead',options=dict(maxiter=600,maxfev=600,xatol=.1,fatol=.01)); best=r if best is None or r.fun<best.fun else best
    print(n,best.x.round(1),[round(float(v),4) for v in loss(best.x,True)]); OUT[n]=[float(v) for v in best.x]
json.dump(OUT,open('tmp/thumb_%s.json'%sys.argv[1],'w',encoding='utf8'),ensure_ascii=False)
