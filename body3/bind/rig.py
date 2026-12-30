# 骨架和权重，全部按几何来，不认点名和点序。写 rig.json、tmp/w.npz、tmp/rig.npz
# 做法：腋窝、裆 = 从下往上扫时两块连到一起的那个点；四肢中线 = 逐段切截面取形心；手和脚按甲片对位到 手脚库.npz，直接用里面的关节和手指权重
from core import *; import core,heapq,itertools,collections
from scipy.spatial import cKDTree; from scipy.sparse.csgraph import dijkstra,connected_components
hy=lambda *p:np.array(p,float); un=lambda v:v/np.linalg.norm(v); LB=None
E=np.unique(np.sort(np.concatenate([FQ[:,[0,1]],FQ[:,[1,2]],FQ[:,[2,3]],FQ[:,[3,0]]]),1),axis=0); EL_=np.linalg.norm(HI0[E[:,0]]-HI0[E[:,1]],axis=1); G=sp.coo_matrix((np.r_[EL_,EL_],(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(NHI,NHI)).tocsr()
def geo(src): return dijkstra(G,indices=np.asarray(src),min_only=True)
def merge(a,b,keep):
    """从下往上加点，a、b 两个种子所在的块连上的那个点"""
    par=np.arange(NHI)
    def f(x):
        while par[x]!=x: par[x]=par[par[x]]; x=par[x]
        return x
    on=np.zeros(NHI,bool)
    for i in np.argsort(HI0[:,2]):
        if not keep[i]: continue
        on[i]=True
        for j in G.indices[G.indptr[i]:G.indptr[i+1]]:
            if on[j]: par[f(j)]=f(i)
        if on[a] and on[b] and f(a)==f(b): return i,np.array([f(k)==f(a) if on[k] else False for k in range(0)])
# ---------------- 手、脚对位 ----------------
def kabsch(A,B):                                     # 带整体缩放
    ca,cb=A.mean(0),B.mean(0); U,s,V=np.linalg.svd((A-ca).T@(B-cb)); D=np.diag([1,1,np.sign(np.linalg.det(V.T@U.T))]); k=float(np.clip((s*np.diag(D)).sum()/((A-ca)**2).sum(),.8,1.25)); Rr=k*V.T@D@U.T; return Rr,cb-Rr@ca
def comps(P,F,nail):
    F=np.asarray([f for f in F if all(nail[i] for i in f)]); a=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,3]]]); n=len(P); k,l=connected_components(sp.coo_matrix((np.ones(len(a)),(a[:,0],a[:,1])),(n,n)),directed=False); u=np.unique(F); L=[u[l[u]==c] for c in np.unique(l[u])]; return [P[x].mean(0) for x in L if len(x)>3]
nailv=np.zeros(NH,bool); nailv[[i for f,m in zip(FH,MATC) if m==2 for i in f]]=True; NF=[f for f,m in zip(FH,MATC) if m==2]; zmid=.35*PH[:,2].max()
def place(LP,LF,Ln,up):
    """甲片中心配对（五片全排列）→ 刚体对位 → 最近点再收几次"""
    A=np.array(comps(LP,LF,Ln)); C=np.array([c for c in comps(PH,NF,nailv) if (c[2]>zmid)==up and c[0]>0]); assert len(A)==5 and len(C)==5,('甲片数不对',len(A),len(C)); best=None
    for pm in itertools.permutations(range(5)):
        Rr,t=kabsch(A,C[list(pm)]); e=np.abs(A@Rr.T+t-C[list(pm)]).max()
        kt=cKDTree(PH); d=np.median(kt.query(LP@Rr.T+t)[0]) if e<.004 else 9
        if best is None or d<best[0]: best=(d,Rr,t)
    d,Rr,t=best; kt=cKDTree(PH)
    for _ in range(25):
        q=LP@Rr.T+t; dd,i=kt.query(q); m=dd<max(.0015,np.median(dd)*2.5); Rr,t=kabsch(LP[m],PH[i[m]])
    dd=kt.query(LP@Rr.T+t)[0]; print('对位','手' if up else '脚','偏差 mm 中位 %.3f 九成 %.3f'%(np.median(dd)*1e3,np.percentile(dd,90)*1e3)); return Rr,t
HK=np.load(TP+'/handfoot.npz'); B={}; AX={}; HW=HK['hw']; HBN=[str(x) for x in HK['hb']]; _i={b:i for i,b in enumerate(HBN)}
for b_ in HBN: B[b_]=(HK['hh'][_i[b_]],HK['ht'][_i[b_]])
wr=B['handL'][0]; along=un(B['md1L'][0]-wr); hback=HK['hz'][_i['handL']]; hback=un(hback-along*(hback@along)); thumb=un(np.cross(along,hback)); thumb*=np.sign(thumb@(B['ix1L'][0]-B['lt1L'][0]))
for b_ in HBN[1:]:                                   # 弯曲轴：骨架的 X 轴，方向取“往掌心弯为正”
    x_=un(HK['hx'][_i[b_]]); d_=un(B[b_][1]-B[b_][0]); z_=HK['hz'][_i[b_]]; AX[b_]=x_*np.sign(np.cross(x_,d_)@-z_)
B['handL']=(wr,(B['md1L'][0]+B['rg1L'][0])/2)
# 脚：按脚长定。踝在脚跟前 27% 脚长、高 35.5%；脚掌关节在 70%，左右取那一截的正中
_f=HI0[(HI0[:,0]>0)&(HI0[:,2]<.06)]; hl,tp=_f[:,1].max(),_f[:,1].min(); LF=hl-tp; _m=lambda q:(q.min()+q.max())/2; _z=.355*LF; _q=HI0[(HI0[:,0]>0)&(HI0[:,0]<.2)&(abs(HI0[:,2]-_z-.015)<.007)]; _b=lambda y:_m(_f[abs(_f[:,1]-y)<.006][:,0])
an=hy(_m(_q[:,0]),hl-.27*LF,_z); ba=hy(_b(hl-.70*LF),hl-.70*LF,.072*LF); B['footL']=(an,ba); B['toeL']=(ba,hy(_b(tp+.03*LF+.006),tp+.03*LF,.05*LF)); print('脚长 mm %.0f'%(LF*1e3),'踝',np.round(an,4),'脚掌',np.round(ba,4))
# ---------------- 腋窝、裆 ----------------
left=HI0[:,0]>-1e-9; tipi=cKDTree(HI0).query(B['md3L'][1])[1]; toei=cKDTree(HI0).query(B['toeL'][1])[1]; toer=cKDTree(HI0).query(B['toeL'][1]*[-1,1,1])[1]
pit=merge(tipi,toei,left)[0]; cro=merge(toei,toer,np.ones(NHI,bool))[0]; PIT,CRO=HI0[pit],HI0[cro]; print('腋窝',np.round(PIT,4),'裆',np.round(CRO,4))
def comp(seed,keep):
    s={seed}; q=[seed]
    while q:
        a=q.pop()
        for c in G.indices[G.indptr[a]:G.indptr[a+1]]:
            if c not in s and keep[c]: s.add(c); q.append(c)
    m=np.zeros(NHI,bool); m[list(s)]=True; return m
armlow=comp(tipi,left&(HI0[:,2]<PIT[2]-1e-9)); leglow=comp(toei,left&(HI0[:,2]<CRO[2]-1e-9))
# ---------------- 胳膊中线：从腕往上逐段切 ----------------
def march(p,d,keep,step=.010,stop=lambda c,r:False,nmax=60):
    C,Rr=[],[]
    for _ in range(nmax):
        Q=section(HI0,FQ,p,d,keep); 
        if len(Q)<8: break
        A,c=areac(Q,d); r=np.sqrt(abs(A)/np.pi)
        if stop(c,r*np.sqrt(max(0,1-d[2]**2))): break
        C.append(c); Rr.append(r); d=un(un(C[-1]-C[-4])*.5+d*.5) if len(C)>4 else d; p=c+d*step
    return np.array(C),np.array(Rr)
d0=-along; C,RA=march(wr+d0*.012,d0,armlow,stop=lambda c,r:c[2]+1.25*r>PIT[2]-.004); assert len(C)>15,'胳膊中线没走通'
def line(Q): c=Q.mean(0); u,s,v=np.linalg.svd(Q-c); d=v[0]*np.sign(v[0]@(Q[-1]-Q[0])); return c,d,((Q-c-np.outer((Q-c)@d,d))**2).sum()
ra=float(np.median(RA[int(len(C)*.60):])); LC=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]
def joint(d,c,i): p=c+d*((PIT[2]+1.9*ra-c[2])/d[2]); return p                                                       # 肩关节：上臂中线延长到腋窝以上 1.9 倍臂半径
sh=joint(un(C[-1]-C[-6]),C[-1],0)
for _ in range(3):                                   # 两段直线找肘的折点，再用肘以上的一段重定上臂中线
    tot=LC[-1]+np.linalg.norm(sh-C[-1]); best=min(range(4,len(C)-4),key=lambda i:(line(C[:i+1])[2]+line(C[i:])[2] if .38<LC[i]/tot<.58 else 9)); l1,l2=line(C[:max(4,best-1)]),line(C[min(int(np.searchsorted(LC,LC[best]+.045)),len(C)-6):]); bend=np.degrees(np.arccos(np.clip(l1[1]@l2[1],-1,1))); sh=joint(l2[1],l2[0],0)
_q=HI0[left&(abs(HI0[:,2]-sh[2])<.007)]; sh=hy(max(sh[0],_q[:,0].max()-1.25*ra),sh[1],sh[2])      # 肩头的球心：离外侧皮肤 1.25 倍臂半径
if bend<3: best=int(np.argmin(abs(LC/tot-.45)))
else:                                                # 两条中线最近的地方就是折点
    c1,d1,c2,d2=l1[0],l1[1],l2[0],l2[1]; M=np.array([[1,-d1@d2],[d1@d2,-1]]); a1,a2=np.linalg.solve(M,[(c2-c1)@d1,(c2-c1)@d2]); best=int(np.argmin(np.linalg.norm(C-((c1+d1*a1)+(c2+d2*a2))/2,axis=1)))
fwd=np.array([0,-1.,0]); ax_=un(C[best]-sh); fw_=un(fwd-ax_*(fwd@ax_)); el=C[best]-fw_*RA[best]*.25; print('肩',np.round(sh,4),'肘',np.round(el,4),'肘处折角 %.1f'%bend,'臂长 上 %.0f 前 %.0f'%(np.linalg.norm(sh-el)*1e3,np.linalg.norm(wr-el)*1e3))
# ---------------- 腿、躯干 ----------------
def cut(z,keep): Q=section(HI0,FQ,hy(0,0,z),hy(0,0,1.),keep); return Q
noarm=left&~armlow; ph_=lambda z:cut(z,noarm)
zz=np.arange(CRO[2]+.005,CRO[2]+.085,.004); wdt=np.array([ph_(z)[:,0].max() for z in zz]); top_=zz[wdt>wdt.max()-.0012]; zh=float(np.clip(top_.mean(),CRO[2]+.030,CRO[2]+.055)); Q=ph_(zh); xw=Q[:,0].max(); Q=Q[Q[:,0]>.3*xw]; dp_=np.ptp(Q[:,1]); hp=hy(xw*.53,Q[:,1].max()-min(max(.58*dp_,.082),.64*dp_),zh)      # 坐面要离髋关节 75–95 毫米，关节后面至少留 82
zs=np.linspace(an[2]+.47*(zh-an[2]),an[2]+.66*(zh-an[2]),40); bk=np.array([cut(z,leglow)[:,1].max() for z in zs]); ch=np.interp(zs,[zs[0],zs[-1]],[bk[0],bk[-1]]); i=int(np.argmin(bk-ch)); zk=zs[i] if (ch-bk)[i]>.002 else an[2]+.562*(zh-an[2]); Q=cut(zk,leglow); Ak,ck=areac(Q,hy(0,0,1.)); rk=np.sqrt(abs(Ak)/np.pi); kn=hy(ck[0],Q[:,1].min()+.335*np.ptp(Q[:,1]),zk)
zt=np.arange(zh+.10,PIT[2]-.06,.005); wt=[ph_(z)[:,0].max() for z in zt]; zw=float(np.clip(zt[int(np.argmin(wt))],.92,.98)); ztop=float(np.load(TP+'/raw.npz')['ringh'][:,2].mean())
def ys(z,f): Q=ph_(z); Q=Q[Q[:,0]<.05]; return float(Q[:,1].max()-f*np.ptp(Q[:,1]))
s0,s1,s2,s3=[hy(0,ys(z,f),z) for z,f in((zh+.028,.50),(zw-.040,.38),(zw+.095,.34),(ztop-.050,.36))]; s3[2]=ztop-.040; at_=hy(0,-.002,ztop+.036); print('胯',np.round(hp,4),'膝',np.round(kn,4),'腰最细 z %.3f'%zw,'脊柱 y',np.round([s0[1],s1[1],s2[1],s3[1]],4))
JT=np.load(TP+'/joints.npz'); JT={q:JT[q] for q in JT.files}
if '肩_L' in JT:                                     # 形体自带解剖位置的关节，直接用；上面算的只当后备
    s0,s1,s2,s3,at_=[JT[q] for q in('盆','腰','胸','颈','头')]; print('用自带关节。和自动算的差 mm：肩 %.0f 肘 %.0f 胯 %.0f 膝 %.0f'%tuple(np.linalg.norm(p-JT[q])*1e3 for p,q in((sh,'肩_L'),(el,'肘_L'),(hp,'髋_L'),(kn,'膝_L')))); sh,el,hp,kn=[JT[q+'_L'] for q in('肩','肘','髋','膝')]
    if np.linalg.norm(JT['腕_L']-wr)<.03: wr=JT['腕_L']; B['handL']=(wr,B['handL'][1])
    if np.linalg.norm(JT['踝_L']-an)<.03: an,ba=JT['踝_L'],JT['趾_L']; B['footL']=(an,ba); B['toeL']=(ba,B['toeL'][1])
    if '趾大' in HK.files: T1,T5=HK['趾大'],HK['趾五']; ba=(T1+T5)/2*[1,1,0]+[0,0,(T1[2]+T5[2])/2]; ba=ba+un(T1-T5)*0; B['footL']=(an,ba); B['toeL']=(ba,B['toeL'][1])      # 前掌的弯折线：大趾根到小趾根
B['root']=(hy(0,0,0),hy(0,0,.12)); B['hips']=(s0,s1); B['spine']=(s1,s2); B['chest']=(s2,s3); B['neck']=(s3,at_); B['head']=(at_,hy(0,-.010,1.600)); yf=ys(PIT[2]+.035,1.); B['bowK']=(hy(0,yf-.008,PIT[2]+.035),hy(0,yf-.020,PIT[2]+.035)); B['bow']=(hy(0,yf-.020,PIT[2]+.035),hy(0,yf-.025,PIT[2]-.055))
B['clavL']=(JT['锁_L'] if '锁_L' in JT else hy(.020,ys(min(sh[2]+.012,ztop-.055),1.)+.034,sh[2]+.016),sh); B['uarmL']=(sh,el); B['farmL']=(el,wr); B['ftwL']=((el+wr)/2,wr); B['thighL']=(hp,kn); B['shinL']=(kn,an)
Q=ph_(zw-.015); hx_,yc,hw=Q[:,0].max(),(Q[:,1].max()+Q[:,1].min())/2,np.ptp(Q[:,1])/2
for k in range(8): a=k*np.pi/4; B['skirt%d'%k]=(hy((hx_+.006)*np.sin(a),yc-(hw+.006)*np.cos(a),zw-.015),hy((hx_+.085)*np.sin(a),yc-(hw+.080)*np.cos(a),zw-.310))
for q in BN:
    if q not in B: B[q]=tuple(p*np.array([-1,1,1]) for p in B[q[:-1]+'L'])
json.dump({q:dict(parent=PA[q],head=web(B[q][0]),tail=web(B[q][1])) for q in BN},open(RJ,'w',encoding='utf8'),indent=1,ensure_ascii=False)
# ---------------- 权重：先在细分点上量距离，控制点取自己那一个（细分的前 N 点就是控制点） ----------------
h_=slice(0,NH); W=np.zeros((NH,len(BN))); P=HI0[h_]; z=P[:,2]; col=lambda b:BI[b]
ch=SM(z,s1[2]+.075,s2[2]+.070); hi=(1-SM(z,s1[2]-.045,s1[2]+.060))*(1-ch); TR=np.zeros_like(W); TR[:,col('chest')]=ch; TR[:,col('hips')]=hi; TR[:,col('spine')]=1-ch-hi
bd=collections.Counter(tuple(sorted(e)) for f in FC for e in zip(f,f[1:]+f[:1])); seam=sorted({v for e,c in bd.items() if c==1 for v in e}); _nl=set(i for f,m in zip(FC,MATC) if m==2 for i in f); assert all(P0[v,2]>1.2 or v in _nl for v in seam),'脖子上口和甲片以外还有开口'; seam=[v for v in seam if P0[v,2]>1.2]; seamh=np.array([i for i in seam if i<NH]); assert len(seam)==32,('脖口点数',len(seam))
g=geo(seam)[h_]; nk=np.interp(g,[0,.008,.018,.032,.060],[1,.93,.66,.26,0]); hd=.18*np.interp(g,[0,.012],[1,0]); TR=TR*(1-nk)[:,None]; TR[:,col('neck')]+=nk*(1-hd); TR[:,col('head')]+=nk*hd
# 臂根的分界：过腋窝和肩头正上方的一个面，只取和手连着的那一侧
q=HI0[left]; m=(abs(q[:,0]-(sh[0]+.45*ra))<.012)&(q[:,2]>sh[2]); T_=hy(sh[0]+.45*ra,sh[1],q[m,2].max() if m.any() else sh[2]+ra); npl=un(np.cross(T_-PIT-hy(0,(T_-PIT)[1],0),hy(0,1,0))); npl*=np.sign(npl[0]); s=(HI0-PIT)@npl; armh=comp(tipi,left&(s>0)); rimE=E[armh[E[:,0]]!=armh[E[:,1]]]; rim=np.unique(rimE); rim=rim[left[rim]]; ga=geo(rim)*np.where(armh,1,-1); u=SM(ga,-1.05*ra,1.05*ra)[h_]; arm=armh[h_]; u=np.where(HI0[h_,0]>1e-6,u,0); u=np.where(arm,u,u*(1-SM(PIT[2]+.004-z,0,.045)))      # 腋窝以下的躯干侧面归胸廓，抬臂时不被扯成蝙蝠袖
q=P-B['clavL'][0]; a_=sh-B['clavL'][0]; s_=np.clip(q@a_/(a_@a_),0,1); cl=.62*SM(s_,.10,.95)*SM(z,PIT[2]-.020,sh[2]+.005); cl=np.where(g<.03,cl*g/.03,cl); cl=np.where(P[:,0]>-1e-9,cl,0)
W=TR*((1-u)*(1-cl))[:,None]; W[:,col('clavL')]+=(1-u)*cl; ax=un(el-sh); fa=un(wr-el); re=RA[best]
e=SM((P-el)@un(ax+fa),-.95*re,.95*re); hw_=SM((P-wr)@fa,-.016,.013); tw=SM(((P-el)@fa)/np.linalg.norm(wr-el),.18,.93); A_=np.where(arm,1.,0)
W[:,col('uarmL')]+=u*np.where(arm,1-e,1); W[:,col('farmL')]+=u*A_*e*(1-hw_)*(1-tw); W[:,col('ftwL')]+=u*A_*e*(1-hw_)*tw; W[:,col('handL')]+=u*A_*e*hw_
# 手指：定稿自带的权重；腕口一圈原来全归手，揉到前臂
fin=HW[:,[i for i,b in enumerate(HBN) if b!='handL']]; O=fin; r=1-O.sum(1); near=HW.sum(1)>.5; W*=r[:,None]
for j,b in enumerate([b for b in HBN if b!='handL']): W[:,col(b)]+=O[:,j]
print('手指权重 自带',int(near.sum()))
# 大腿根：前面过渡窄、沿腹股沟斜线；后面过渡宽；中线归骨盆
# 腿和骨盆的分界是一条斜面（形体4/工具/坐姿规则.py 的 腿权重）：前面在腹股沟，后面低到臀下，臀后面跟骨盆；中线归骨盆
leg=~arm&~near&(z<zw+.02)&(u<.02); y=P[:,1]; dz_=hp[2]-.812; zb=.797+dz_-.50*np.clip(y,-.08,.08); t=(1-SM(z,zb-.050,zb+.050))*SM(np.abs(P[:,0]),0,.028); t=np.where(z<CRO[2]-.055,1,t); q_=SM(CRO[2]-z,0,.05); t=t*(1-q_)+q_*(P[:,0]>1e-6); t=np.where(leg,t,0); W*=(1-t)[:,None]; W[:,col('thighL')]+=t
d=un(un(kn-hp)+un(an-kn)); k=np.where(leg,SM((P-kn)@d,-.90*rk,.90*rk),0); W[:,col('shinL')]+=W[:,col('thighL')]*k; W[:,col('thighL')]*=1-k
d=un(hy(0,-.42,-.91)); k=np.where(leg&(z<an[2]+.08),SM((P-an)@d,-.034,.028),0); W[:,col('footL')]+=W[:,col('shinL')]*k; W[:,col('shinL')]*=1-k
d=un((ba-an)*[1,1,0]+hy(0,-.05,0))
if '趾大' in HK.files: l_=un((T1-T5)*[1,1,0]); d=np.array([l_[1],-l_[0],0]); d*=np.sign(-d[1])
k=np.where(leg&(z<an[2]),SM((P-ba)@d,-.015,.013),0); W[:,col('toeL')]+=W[:,col('footL')]*k; W[:,col('footL')]*=1-k
# ---------------- 理一遍 ----------------
nb=sp.lil_matrix((NH,NH))
for f in FH:
    for a,b in zip(f,f[1:]+f[:1]): nb[a,b]=1; nb[b,a]=1
nb=nb.tocsr(); dg=np.asarray(nb.sum(1)).ravel(); sw_=[BI[(b_[:-1]+{'L':'R','R':'L'}[b_[-1]]) if b_[-1] in 'LR' and b_!='root' else b_] for b_ in BN]; ce=np.array(CEN); free=~near&(z>an[2]+.09)&(g>.006)
for _ in range(2): A=(nb@W)/dg[:,None]; A[ce]=(A[ce]+A[ce][:,sw_])/2; W[free]=.6*W[free]+.4*A[free]
W[seamh]=0; W[seamh,col('head')]=.18; W[seamh,col('neck')]=.82; W[ce]=(W[ce]+W[ce][:,sw_])/2
def top4(W,k=4,e=.004):
    W=np.where(W<e,0,W); r=np.argsort(-W,1,'stable'); o=np.zeros_like(W); i=np.arange(len(W))[:,None]; o[i,r[:,:k]]=W[i,r[:,:k]]; return o/o.sum(1,keepdims=True)
W=top4(W); WC=W[idx].copy(); m=sg<0; WC[m]=WC[m][:,sw_]; WH=top4(S@WC); mi=mirh(); WH=top4((WH+WH[mi][:,sw_])/2)
fi=WH[:,[BI[f+'%d%s'%(k,s)] for f in('ix','md','rg','lt','th') for k in(2,3) for s in 'LR']].max(1)>0;  r_=HI0[:,0]<-1e-9; WH[r_]=WH[mi[r_]][:,sw_]; r_=abs(HI0[:,0])<=1e-9; q_=np.minimum(WH[r_],WH[r_][:,sw_]); WH[r_]=q_/q_.sum(1,keepdims=True)                # 指节处自带的权重本来就只有两根；虎口、指根不硬砍，砍了会出台阶
print('骨',len(BN),'每点最多',(WH>0).sum(1).max(),'指节处超过两根的点',int(((WH>.02).sum(1)>2)[WH[:,[BI[f+'%d%s'%(k,s)] for f in('ix','md','rg','lt','th') for k in(2,3) for s in 'LR']].max(1)>.3].sum()),'左右差 %.1e'%np.abs(WH-WH[mi][:,sw_]).max())
np.savez(TP+'/w.npz',WC=WC,WH=WH,sw=np.array(sw_),seam=np.array(seam),seamz=HI0[seam,2],seamh=np.unique(np.concatenate([[i for e,k_ in collections.Counter(tuple(sorted(e)) for f in FQ.tolist() for e in zip(f,f[1:]+f[:1])).items() if k_==1 for i in e if HI0[i,2]>1.2]]))); np.savez(TP+'/rig.npz',bones=np.array(BN),head=np.array([B[b_][0] for b_ in BN]),tail=np.array([B[b_][1] for b_ in BN]),axn=np.array(list(AX)),axv=np.array(list(AX.values())),hand=np.array([wr,along,thumb,hback]),marks=np.array([PIT,CRO,[xw,zw,ztop]]))

_f=np.array(FC[:len(FH)]); _l=WC[:,[BI[b] for b in('farmL','ftwL','handL')]].sum(1)[_f].mean(1)>.5; _m=MATC[:len(FH)].copy(); _b=(_m==0)&_l; _m[_b]=1; np.save(TP+'/mat.npy',_m); print('前臂上错标成布面的面，改回皮肤',int(_b.sum()))
