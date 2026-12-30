# 解手势：四指卷到指尖贴掌心；拇指横压在食指、中指中节外面；捏合两指腹相对。python tools/posefit.py 名字 → tmp/pose_名字.json
import sys,json,numpy as np; sys.path.insert(0,'tools'); from pose import *
from scipy.optimize import minimize
FN=['ix','md','rg','lt']; Rf=dict(ix=(.0074,.0066,.0056),md=(.0075,.0067,.0058),rg=(.0071,.0064,.0055),lt=(.0063,.0055,.0048)); RT=(.0100,.0077,.0066)
REST=dict(ix=(12,17,9),md=(15,20,11),rg=(18,22,12),lt=(20,22,12)); BI={b:i for i,b in enumerate(BN)}
hw=R['W'][:,BI['handL']]; pv=(R['part_v'] if 'part_v' in R else None); Pn=R['P']; sel=(hw>.45)&((Pn-hd[0])@Nn<-.004)&((Pn-hd[0])@D>.012); PALM=Pn[sel]
def chain(names,rots):
    M=[];A=np.eye(4)
    for b,rs in zip(names,rots):
        L=np.eye(4)
        for a,t in rs: q=np.eye(4); q[:3,:3]=rot(a,t); L=L@q
        k=BI[b]; h=np.eye(4); h[:3,3]=R['head'][k]; hi=np.eye(4); hi[:3,3]=-R['head'][k]; A=A@h@L@hi; M.append(A)
    return M
def fing(f,a,spread=0):
    nm=[f+'%dL'%j for j in(1,2,3)]; rs=[[flex(nm[j],a[j]-REST[f][j])] for j in range(3)]
    if spread: rs[0]=[(Nn*np.sign(np.dot(np.cross(Nn,Wr),D)),spread)]+rs[0]
    return nm,rs
def pts(names,M):
    o=[]
    for b,m in zip(names,M):
        k=BI[b]; h,t=R['head'][k],R['tail'][k]; t=h+(t-h)*(.80 if b[2]=='3' else 1); o.append(((m@np.r_[h,1])[:3],(m@np.r_[t,1])[:3]))
    return o
def sd(a,b,c,d,n=7):
    u=np.linspace(0,1,n)[:,None]; p=a+(b-a)*u; q=c+(d-c)*u; return np.sqrt(((p[:,None]-q[None])**2).sum(-1)).min()
def palmgap(seg,r): u=np.linspace(.3,1,5)[:,None]; p=seg[0]+(seg[1]-seg[0])*u; return np.sqrt(((p[:,None]-PALM[None])**2).sum(-1)).min()-r
def padn(b,m): k=BI[b]; t=R['tail'][k]-R['head'][k]; t/=np.linalg.norm(t); return m[:3,:3]@np.cross(R['axv'][list(R['axn']).index(b)],t)
ST=dict(握拳=[(4,86,108,66),(0,87,108,66),(-4,89,108,66),(-9,90,106,66)],比食指=[(2,4,6,4),(0,87,108,66),(-4,89,108,66),(-9,90,106,66)],捏合=[(3,46,44,22),(0,34,38,20),(-1,26,30,16),(0,20,24,14)],半握=[(2,38,48,26),(0,42,52,28),(-1,46,54,28),(-4,48,52,28)],
 原图捏信封=[(2,30,48,10),(0,66,88,44),(-3,72,92,46),(-6,74,90,44)],原图搭箱沿=[(-1,38,48,20),(0,44,54,22),(1,42,54,22),(5,34,46,18)],原图扒箱沿=[(1,8,80,16),(0,10,82,18),(-1,10,82,18),(-3,8,78,16)])
name=sys.argv[1]; F0=ST[name]; FA={}
for f,(sp,*a) in zip(FN,F0):
    a=list(map(float,a))
    if a[1]>95:                                                # 卷紧到指尖刚贴掌心
        best=None
        for m_ in np.arange(70,97,3):
            for p_ in np.arange(98,113,3):
                for d_ in(58,66,74):
                    n_,rs=fing(f,(m_,p_,d_),sp); M=chain(n_,rs); S=pts(n_,M); g=palmgap(S[2],Rf[f][2]); g2=palmgap(S[1],Rf[f][1]); c=(g*1e3)**2*2+(min(0,g2)*1e3)**2+.004*((m_-a[0])**2+(p_-a[1])**2+(d_-a[2])**2)
                    if best is None or c<best[0]: best=(c,[m_,p_,d_],g)
        a=best[1]; print(f,a,'指尖离掌 mm',round(best[2]*1e3,2))
    FA[f]=[sp]+[float(x) for x in a]
TN=['th1L','th2L','th3L']; tax=[AXF[n] for n in TN]; joint=name in('捏合','原图捏信封')
def segs(FA): return {f:pts(*(lambda n_,rs:(n_,chain(n_,rs)))(*fing(f,FA[f][1:],FA[f][0]))) for f in FN}
S0=segs(FA)
def thumb(x): return chain(TN,[[(D,x[0]),(Nn,x[1]),(Wr,x[2])],[(tax[1],x[3])],[(tax[2],x[4])]])
def loss(x,full=False):
    M=thumb(x); T=pts(TN,M); FS=S0; L=0; mn=9
    if joint: n_,rs=fing('ix',x[5:8],FA['ix'][0]); Mi=chain(n_,rs); FS=dict(S0,ix=pts(n_,Mi)); L+=.02*((x[5:8]-np.array(FA['ix'][1:]))**2).sum()
    for f in FN:
        for i,(a,b) in enumerate(FS[f]):
            for j,(c,d) in enumerate(T):
                if (j==0 and f!='ix') or (joint and f=='ix' and i==2 and j==2): continue
                s=sd(a,b,c,d)-(Rf[f][i]+RT[j]); mn=min(mn,s) if j else mn; L+=(min(0,s-.0002)*1e3)**2*(6 if j else .5)
    pn=padn('th3L',M[2]); tip=T[2][1]; ip=T[2][0]; mid=(tip+ip)/2
    if name in('握拳','比食指'):
        f1,f2=('ix','md') if name=='握拳' else ('md','rg'); a,b=FS[f1][1]; c1=a*.45+b*.55; a,b=FS[f2][1]; c2=a*.45+b*.55
        e1=ip-(c1-Nn*(Rf[f1][1]+RT[1]+.0002)+Wr*(.003 if name=='握拳' else .008)); e2=tip-(c2-Nn*(Rf[f2][1]+RT[2]+.0002)+Wr*.001)
        L+=(e1@e1+1.6*e2@e2)*1e6*.8+40*(1-pn@Nn)
    elif joint:
        k=BI['ix3L']; q=(Mi[2]@np.r_[R['head'][k]*.42+R['tail'][k]*.58,1])[:3]; qn=padn('ix3L',Mi[2]); c=ip*.36+tip*.64; g=np.linalg.norm(c-q)-(.0056+.0066); v=(q-c)/np.linalg.norm(q-c); L+=(g*1e3)**2*6+90*(1-pn@v)+90*(1+qn@v)
    elif name=='半握': a,b=FS['ix'][2]; e=tip-(b-D*.020-Nn*.002+Wr*.004); L+=e@e*1e6*.3+15*(1-abs(pn@D))
    elif name=='原图搭箱沿': e=(tip-hd[0])-(D*.066+Wr*.074-Nn*.030); L+=e@e*1e6*.4
    else: e=(tip-hd[0])-(D*.050+Wr*.004-Nn*.050); L+=e@e*1e6*.4
    L+=.003*(x[0]**2+x[1]**2+x[2]**2)+.03*(max(0,-x[3]-8)**2+max(0,-x[4]-12)**2+max(0,x[3]-58)**2+max(0,x[4]-(12 if name=='原图搭箱沿' else 68))**2)
    return (L,mn,float(pn@Nn)) if full else L
s1=np.sign(np.dot(np.cross(D,Wr),-Nn)); best=None; ext=FA['ix'][1:] if joint else []
for s0 in([30*s1,0,0,30,30],[45*s1,10,25,45,45],[45*s1,-15,-25,45,45],[20*s1,25,-35,30,40],[20*s1,-25,35,30,40],[60*s1,0,0,20,50]):
    r=minimize(loss,np.r_[s0,ext],method='Powell',options=dict(maxiter=8,maxfev=1100,xtol=.05,ftol=1e-3)); best=r if best is None or r.fun<best.fun else best
r=minimize(loss,best.x,method='Nelder-Mead',options=dict(maxfev=900)); x=r.x; print(name,'拇指',x.round(1),'损失/最小间隙/指腹朝掌',[round(float(v),4) for v in loss(x,True)])
if joint: FA['ix'][1:]=[float(v) for v in x[5:8]]
json.dump(dict(f=FA,th=[float(v) for v in x[:5]]),open('tmp/pose_%s.json'%name,'w',encoding='utf8'),ensure_ascii=False)
