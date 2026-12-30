# 发片表 -> 网格数据
import numpy as np,pickle,sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from shell import Gen; from scipy.interpolate import PchipInterpolator as PC, CubicSpline as CS
import table
g=Gen(); MM=.001
def SHO(p,e):                                      # 中分线处压下去一点，两边成圆肩
    f=np.where(np.abs(e[:,0])>85,1-np.clip((e[:,1]-.05)/.08,0,1),1-np.clip((e[:,1]-.12)/.1,0,1))
    return -4*np.exp(-(p[:,0]/.014)**2)*f
def sps(x,Y,q,sg=.035,top=1):
    """走线：先按表插值，再抹匀，最后用三次样条取点，中间没有折角；两端不动"""
    from scipy.ndimage import gaussian_filter1d as gf; t=np.linspace(0,1,401); D=sp(x,Y,t); w=np.clip(np.minimum(t,1-t)/(2.2*sg),0,1)[:,None]; w=w*w*(3-2*w)*(sm(.05,.2,t)[:,None] if top else 1); D=D+(gf(D,sg*400,axis=0,mode='nearest')-D)*w; return CS(t,D)(q)
def sp(x,Y,q): return np.stack([PC(x,Y[:,i])(q) for i in range(Y.shape[1])],1)
def WS(ph,s):                                       # 鬓发到脸颊高度略鼓一点；侧面和后面的宽窄全由外壳表决定（shell.D）
    ph=(ph+180)%360-180; q=np.abs(ph); A=0*np.exp(-((q-96)/26)**2)*(1-np.clip((q-82)/16,0,1)); up=np.clip((s-.35)/.4,0,1); up=up*up*(3-2*up); dn=1-np.clip((s-.80)/.25,0,1)**1.6
    return A*up*dn
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
prof=lambda x:np.maximum(0,1-abs(x)**2.1)**.8         # 截面：中间鼓、两边圆着收下去
HT=np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'headtri.npz'))['T']
def hit(o,d,HT=HT):                                        # 射线到头表面的距离（米），打不中给 .1
    a,b,c=HT[:,0],HT[:,1],HT[:,2]; e1,e2=b-a,c-a; h=np.cross(d,e2); k=(e1*h).sum(1); ok=np.abs(k)>1e-12; k=np.where(ok,k,1); q=o-a; u=(q*h).sum(1)/k; r=np.cross(q,e1); v=(r@d)/k; t=(e2*r).sum(1)/k
    t=t[ok&(u>=0)&(v>=0)&(u+v<=1)&(t>1e-4)]; return t.min() if len(t) else .1
_in={}
def rin(th,z,ring=0):
    """内层的两张弧面：绕颈子的水平半径（米）。外圈 0 贴在外层发束背后；里圈 1 从头骨下来就往脖子靠，把中间的空填上"""
    if not _in:
        from scipy.ndimage import gaussian_filter as gf2
        from scipy.interpolate import RegularGridInterpolator as RG
        from shell import section_r
        T=HT; c=T.mean(1); keep=~((np.abs(c[:,0])>.098)&(c[:,2]<1.437)&(c[:,2]>1.34)&(c[:,1]>-.03)); T=T[keep]
        TH=np.arange(70,291,5.); Z=np.arange(1.22,1.475,.0085); K=np.zeros((len(TH),len(Z)))
        for i,a in enumerate(TH):
            d=np.array([np.sin(np.radians(a)),-np.cos(np.radians(a)),0]); 
            for j,h in enumerate(Z): K[i,j]=.2-min(hit(np.array([0,0,h])+d*.2,-d,T),.2)
        A,B=np.meshgrid(TH,Z,indexing='ij'); R=section_r(A,B,np.zeros(A.shape)); G=np.interp(B,[1.22,1.27,1.31,1.36,1.41,1.47],INS); a_=.004; K=np.minimum(K,.2)
        def f(q): M=a_*np.logaddexp(q/a_,(K+.0035)/a_); M=gf2(M,(1.6,1.6),mode='nearest'); return RG((TH,Z),np.maximum(M,K+.0025),bounds_error=False,fill_value=None)
        Ks=gf2(K,(1.5,2.5),mode='nearest'); mix=np.interp(B,[1.22,1.27,1.31,1.36,1.41,1.47],MIX); _in[0]=f(R-G); _in[1]=f(np.maximum(Ks*(1-mix)+(R-G)*mix,Ks+.0165*sm(1.445,1.405,B)))
    return _in[ring](np.stack(np.broadcast_arrays(np.asarray(th,float)%360,z),-1))
INS=[.022,.022,.022,.022,.023,.024]                    # 外圈比外壳往里多少
MIX=[.25,.30,.38,.45,.45,.40]                          # 里圈在脖子(0)和外圈(1)之间的位置
def sheet(t):
    """内层宽片：u 从 -1（她右耳后）到 1（她左耳后），都长在同一张弧面上，一片压一片；末端四分之一收成内扣的弯尖"""
    u=t['u']; a=abs(u); sg=1 if u>=0 else -1; m=t.get('m',12); q=1-(1-np.linspace(0,1,m+1))**1.18; z=1.447+(t['z1']-1.447)*q; th=180-sg*a*(57+21*q**1.1)+t.get('dx',0)*np.clip((q-.55)/.45,0,1)**1.7
    q0=t.get('q0',.74); k=1-np.clip((q-q0)/(1-q0),0,1)**1.75; hw=t['hw']*(.94+.06*sm(0,.4,q))*k*MM; cu=t.get('cu',13)*np.clip((q-.58)/.42,0,1)**1.7; xs=np.linspace(-1,1,5); xi=[.6,0,-.6]; sh=t.get('tilt',1.8)
    def P(x,h):
        A=th+np.degrees(x*hw/.1); r=rin(A,z,1 if t.get('dep') else 0)+(h-cu)*MM; return np.stack([r*np.sin(np.radians(A)),-r*np.cos(np.radians(A)),z],1)
    f=np.clip(k,0,1); ring=[P(x,(2.6*(1-x*x)-sg*x*sh)*f+1.+t.get('dep',0)) for x in xs]+[P(x,(2.6*(1-x*x)-sg*x*sh)*f-(1.6*(1-x*x)+.5)*f+1.+t.get('dep',0)) for x in xi]
    V=np.stack(ring,1); K=V.shape[1]; V=V.reshape(-1,3); C=ring[2]; V=np.vstack([V[:m*K],C[-1:]]); F=[]
    for i in range(m):
        for j in range(K): a_,c=i*K+j,i*K+(j+1)%K; F.append((a_,c,m*K) if i==m-1 else (a_,c,c+K,a_+K))
    F+=[(0,7,1),(1,7,6),(1,6,2),(2,6,3),(3,6,5),(3,5,4)]; fm=F[K*4+2]; nn=np.cross(V[fm[1]]-V[fm[0]],V[fm[2]]-V[fm[0]])
    if nn@(C[4]*np.array([1,1,0]))<0: F=[x[::-1] for x in F]
    n=len(V); zs=np.linspace(.4,1.2,200); s_=np.interp(-z,-g.p(np.full(200,115.),zs)[:,2],zs); us=[(x+1)/2 for x in list(xs)+xi]; uv=np.array([(x,y) for y in q for x in us])[:n]; uv[-1]=(.5,1); sv=np.repeat(s_,K)[:n].copy(); sv[-1]=s_[-1]
    return dict(name=t['name'],V=V,F=F,uv=uv,under=np.tile([0]*5+[1.]*3,m+1)[:n],shd=np.ones(n),sd=0,sw=1.,hl=np.zeros(n),CS=s_,CP=C,ow=sm(.66,.95,uv[:,1])**1.6*np.interp(uv[:,1],[0,.9,1],[1,1,0])*(.35 if t.get('dep') else 1),inner=1,grp='hairB1',step=6,s=sv,K=K,m=m,no=5,W=t['hw']*2*MM)
def free(t):
    """贴着颈侧的短发片：直接给空间走线（米）和半宽（毫米），截面同样是扁菱形、尾端收尖"""
    X=np.array(t['xyz'],float); hw=np.array(t['hw'],float); m=t.get('m',10); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X,axis=0),axis=1))]; d/=d[-1]; q=np.linspace(0,1,m+1); C=sp(d,X,q); w=np.maximum(PC(d,hw)(q),0); w[-1]=0
    T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); n=C-np.array([0,.0,0]); n[:,2]=0; n/=np.linalg.norm(n,axis=1,keepdims=True); n=n-T*(n*T).sum(1,keepdims=True); n/=np.linalg.norm(n,axis=1,keepdims=True); b=np.cross(T,n); th=np.minimum(w*.45,5.)
    from scipy.ndimage import gaussian_filter1d as gf
    dd=np.array([min(hit(c+k*b_*w_*.7*MM+n_*.07,-n_)-.07 for k in(-1,0,1)) for c,b_,n_,w_ in zip(C,b,n,w)]); up=np.maximum(0,th*.45*MM+.0008-dd); up=np.maximum(gf(up,1.),up); C=C+n*up[:,None]      # 陷进皮肤的往外推
    ring=[C-b*(w*MM)[:,None],C+n*(th*MM)[:,None],C+b*(w*MM)[:,None],C-n*(th*.45*MM)[:,None]]; K=4; V=np.stack(ring,1).reshape(-1,3); V=np.vstack([V[:m*K],C[-1:]]); F=[(0,3,2,1)]
    for i in range(m):
        for j in range(K): a,c=i*K+j,i*K+(j+1)%K; F.append((a,c,m*K) if i==m-1 else (a,c,c+K,a+K))
    f=F[1+4*3+1]; nn=np.cross(V[f[1]]-V[f[0]],V[f[2]]-V[f[0]])
    if nn@n[3]<0: F=[x[::-1] for x in F]
    N_=len(V); zs=np.linspace(.4,1.15,200); s_=np.interp(-C[:,2],-g.p(np.full(200,79. if t.get('step')==5 else 115.),zs)[:,2],zs); uv=np.array([(x,y) for y in q for x in (0,.5,1,.5)])[:N_]; uv[-1]=(.5,1); sv=np.repeat(s_,K)[:N_].copy(); sv[-1]=s_[-1]
    return dict(name=t['name'],V=V,F=F,uv=uv,under=np.tile([0,0,0,1.],m+1)[:N_],shd=np.ones(N_),sd=0,sw=1.,hl=np.zeros(N_),CS=s_,CP=C,ow=np.interp(uv[:,1],[0,.7,.93,1],[1,1,.6,0])*.8,inner=t.get('inner',0 if t.get('step')==5 else 1),grp=t.get('grp','hairB1'),step=t.get('step',6),s=sv,K=K,m=m,no=3,W=w.max()*2*MM)
def strand(t):
    if t.get('xyz'): return free(t)
    if 'u' in t: return sheet(t)
    A=np.array([r[:2] for r in t['rows']],float); B=np.array([r[-2:] for r in t['rows']],float); M=np.array([r[2:4] if len(r)==6 else ((r[0]+r[2])/2,(r[1]+r[3])/2) for r in t['rows']],float)
    m=t.get('m',20); no=t.get('n',5); inner=t.get('inner',0); st=t['step']; s0=A[0,1]; top=s0<.02; isb=st==4
    if t.get('flat'): f=np.array(t['flat'],float); tipA,tipB=f[:2],f[2:]
    else: tipA=tipB=np.array(t['tip'],float)
    A=np.vstack([A,tipA]); B=np.vstack([B,tipB]); M=np.vstack([M,(tipA+tipB)/2])
    P=g.p(M[:,0],M[:,1]); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; L=d[-1]; d/=L
    fine=m>=40; q=np.linspace(0,1,m+1); q=(q if t.get('c3') else 1-(1-q)**1.08) if fine else 1-(1-q)**1.4 if not top else (lambda z:1-(1-z)**1.22-.035*np.sin(np.pi*z)**2)(q); SP=sps if fine and not t.get('c3') else sp
    if t.get('tips'):                                 # 劈尖的宽片：身体只走到最后一个劈口
        qs=sorted(x[1] for x in t['split']); mb=t.get('mb',14); z=np.linspace(0,1,mb+1); q=qs[0]*(1-(1-z)**1.1-.03*np.sin(np.pi*z)**2)
        for x in qs[1:]: q=np.r_[q,q[-1]+(x-q[-1])*np.array([.5,1.])] if x>q[-1]+1e-6 else q
        m=len(q)-1
    C=SP(d,M,q)
    if t.get('flat'): Ea,Eb=sp(d,A,q),sp(d,B,q)
    else:                                             # 宽度按表走到 q0，之后收成一个长而饱满的叶尖
        dA,dB=A-M,B-M; dA[-1]=dA[-2]; dB[-1]=dB[-2]; Da,Db=SP(d,dA,q),SP(d,dB,q); q0=.72 if isb and 0 else t.get('q0',.6)
        if isb: Ea,Eb=sp(d,A,q),sp(d,B,q)
        else:
            r=np.clip((q-q0)/(1-q0),0,1); k=np.maximum(0,1-r**t.get('pw',1.6)); k[-1]=0; k=np.ones(m+1) if t.get('tips') else k; Ea=C+Da*k[:,None]; Eb=C+Db*k[:,None]
    we=t.get('we',1); Ea=C+(Ea-C)*we; Eb=C+(Eb-C)*we
    if not top and not isb:                           # 根部窄一点，从上面那片底下钻出来
        k=(.45+.55*sm(0,.3,q)) if not t.get('skin') else np.ones(m+1)*1.; Ea=C+(Ea-C)*k[:,None]; Eb=C+(Eb-C)*k[:,None]
    W=np.linalg.norm(g.p(Ea[:,0],Ea[:,1])-g.p(Eb[:,0],Eb[:,1]),axis=1)*1000; W[0]=max(W[0],1.); Wm=W.max()
    if top: W=np.where(q<.12,np.maximum(W,np.interp(.12,q,W)*.8),W)
    vol=t.get('vol',.25); T=np.minimum(W*vol,t.get('cap',12)); T=np.where(W<1e-6,0,T)*(sm(.05,.42,np.minimum(q*t.get('qs',1),1)) if top else (.5 if not t.get('skin') else .3)+(.5 if not t.get('skin') else .7)*sm(0,.25 if not t.get('skin') else .45,q))
    lift=t['lift']*(sm(.10,.45,q) if top else np.ones_like(q))
    if not top and not isb: lift=lift-(9 if not inner else 8)*(1-sm(0,.33,q))
    if st==7: lift=t['lift']-10*(1-sm(0,.60,q))          # 碎发从主束里慢慢浮出来，外轮廓上不起疙瘩
    qz=np.minimum(q*t.get('qs',1),1)
    if t.get('c3'): lift=t['lift']*sm(.10,.42,qz)-1.2*(1-sm(.1,.3,qz))
    cur=t.get('fl',0)*np.clip((q-t.get('f0',.6))/(1-t.get('f0',.6)),0,1)**t.get('fp',1.8)+WS(C[:,0],C[:,1])*(.4 if inner else 1)*(0 if isb else 1)+t.get('arc',0)*np.sin(np.pi*np.clip(q,0,1)**1.6)**1.4
    if isb:                                           # 头带下沿以内再压低，过了下沿才慢慢鼓回来
        sb=np.array([bbot(x) for x in C[:,0]]); lift=lift-np.maximum(0,lift+cur+1.2)*(1-sm(sb+.012,sb+.075,C[:,1]))
    pk=lift+cur; u=np.linspace(-1,1,no); la,lb=t.get('la',0),t.get('lb',0)
    def tilt(x):
        o=(la*max(0,-x)+lb*max(0,x))*np.clip(W/Wm,0,1)**.7*(sm(*t['las'],C[:,1]) if t.get('las') else 1)
        if t.get('snapb') and x>0:                    # 前边一直贴到耳后和脖子的皮肤上，不留看穿的缝
            pb=g.p(Eb[:,0],Eb[:,1]); nb=g.n(Eb[:,0],Eb[:,1]); nh=nb*np.array([1,1,0]); nh/=np.linalg.norm(nh,axis=1,keepdims=True); dd=np.array([hit(a_,-b_) for a_,b_ in zip(pb,nb)])*1000
            from scipy.ndimage import gaussian_filter1d as gf; dd=np.minimum(dd,88); dd=np.minimum(gf(dd,2.4),gf(np.minimum(dd,np.r_[dd[1:],dd[-1]]),1.2)); dd=np.minimum(dd,np.r_[dd[0],dd[:-1]]+7); dd=gf(dd,1.4); o=o-x**1.5*np.maximum(0,dd-3.5+(pk-T))*sm(0,.15,q)*np.clip(W/Wm*1.4,0,1)
        if t.get('c3'): o=o+max(0,x)**1.3*((5.4-(pk-T))*(1-sm(.40,.60,qz)))        # 靠头带那条边压在头带上面
        if t.get('c3'): o=o-1.6*max(0,-x)*(1-sm(.2,.5,qz))
        return o
    at=lambda x: C+(Ea-C)*max(0,-x)+(Eb-C)*max(0,x)
    def dip(p,e):
        f=np.where(np.abs(e[:,0])>85,1-np.clip((e[:,1]-.05)/.08,0,1),1-np.clip((e[:,1]-.12)/.1,0,1)); return -4*np.exp(-(p[:,0]/.014)**2)*f
    def pt(e,h,x):
        p=g.p(e[:,0],e[:,1]); n=g.n(e[:,0],e[:,1]); return p+n*((h+(dip(p,e) if st in(5,6) else 0))*MM)[:,None]
    if t.get('c3'):
        nr=len(A)-1; PP=[];NN=[]
        for x in u:
            e=np.stack([M[i]+(A[i]-M[i])*max(0,-x)+(B[i]-M[i])*max(0,x) for i in range(nr)]); PP.append(g.p(e[:,0],e[:,1])); NN.append(g.n(e[:,0],e[:,1]))
        PP,NN=np.array(PP),np.array(NN); dk=d[:nr]; NN[:,0]=NN[:,0]*.3+np.array([0,-.1,.9])
        ys=np.linspace(-.036,-.0721,12); z0,z1=g.p(np.array([95.]),np.array([0.]))[0,2],g.p(np.array([0.]),np.array([0.]))[0,2]
        ln=np.vstack([np.stack([ys*0,ys,np.interp(-ys,[.0,.08],[z0,z1])],1),g.p(np.zeros(20),np.linspace(.004,B[0,1],20))]); dl=np.r_[0,np.cumsum(np.linalg.norm(np.diff(ln,axis=0),axis=1))]
        for j,x in enumerate(u): PP[j,0]=[np.interp((x+1)/2*dl[-1],dl,ln[:,c]) for c in range(3)]
        def pt(e,h,x):
            j=int(np.argmin(np.abs(u-x))); p=g.p(e[:,0],e[:,1]); n=g.n(e[:,0],e[:,1]); f=np.clip((q-d[2])/(d[3]-d[2]),0,1)[:,None]; f=f*f*(3-2*f)
            p2=CS(dk[:5],PP[j][:5])(np.minimum(q,dk[4])); n2=CS(dk[:5],NN[j][:5])(np.minimum(q,dk[4])); p=p2*(1-f)+p*f; n=n2*(1-f)+n*f; n/=np.linalg.norm(n,axis=1,keepdims=True); p[0,0]=.003*(1 if A[1,0]<0 else -1); n[0,0]=0
            return p+n*((h-4*(1-.8*max(0,x))*np.exp(-(p[:,0]/.014)**2))*MM)[:,None]
    if t.get('skin'):                                 # 短发：根部贴头皮，过了头骨就自然垂下
        cl,hang=t['skin']; hq=PC(np.linspace(0,1,len(hang)),hang)(q); from scipy.ndimage import gaussian_filter1d as gf
        def skin(e):
            pb,nb=g.p(e[:,0],e[:,1]),g.n(e[:,0],e[:,1]); dd=np.array([hit(a_,-b_) for a_,b_ in zip(pb,nb)])*1000; h=-np.minimum(gf(np.minimum(dd,95),.8)-cl,hq); h=gf(np.r_[h],1.5,mode='nearest'); lim=-(dd-1.8)
            for _ in range(6): h=gf(np.maximum(h,lim),.9,mode='nearest')                                            # 躲开皮肤但不出折角
            return np.maximum(h,lim)
        SK={round(float(x),3):skin(at(x)) for x in set(list(u)+[-.5,0.,.5])}; pt0=pt; fl_=t.get('fl',0)*np.clip((q-.55)/.45,0,1)**1.6; ws=WS(C[:,0],C[:,1])*t.get('ws',0)
        pt=lambda e,h,x: pt0(e,SK[round(float(x),3)]+fl_+ws+h,x)
        pk=T*1.; tilt=lambda x:0
    xi=[u[-2],0,u[1]] if no>=5 else ([.5,-.5] if t.get('skin') else [0])
    if t.get('tips'): return split(t,q,u,at,pt,pk,T,W,tilt,C,Wm,MM)
    ring=[pt(at(x),pk-T+T*prof(x)+tilt(x),x) for x in u]+[pt(at(x),pk-T-np.minimum(W*.07,3)*(1-x*x)-.8*(W>1e-6)+tilt(x),x) for x in xi]
    V=np.stack(ring,1); K=V.shape[1]; tip=not t.get('flat'); V=V.reshape(-1,3); F=[]
    if tip: V=np.vstack([V[:m*K],V[m*K:].mean(0)[None]])
    for i in range(m):
        for j in range(K):
            a,b=i*K+j,i*K+(j+1)%K; F.append((a,b,m*K) if tip and i==m-1 else (a,b,b+K,a+K))
    def capf(o):
        out=list(range(no)); inn=[no-1]+list(range(no,K))+[0]; T_=[]; i=j=0
        while i<no-1 or j<len(inn)-1:
            if j>=len(inn)-1 or (i<no-1 and i/(no-1)<=j/(len(inn)-1)): T_.append((out[i],out[i+1],inn[::-1][j])); i+=1
            else: T_.append((out[i],inn[::-1][j+1],inn[::-1][j])); j+=1
        return [tuple(o+x for x in f) for f in T_ if len(set(f))==3]
    if not top: F+=[f[::-1] for f in capf(0)]
    if not tip: F+=capf(m*K)
    fm=np.array(F[(m//2)*K+no//2]); nn=np.cross(V[fm[1]]-V[fm[0]],V[fm[2]]-V[fm[0]]); on=g.n(np.array([C[m//2,0]]),np.array([C[m//2,1]]))[0]
    if nn@on<0: F=[f[::-1] for f in F]
    n=len(V); uv=np.zeros((n,2)); lay=np.zeros(n); us=list((u+1)/2)+[(x+1)/2 for x in xi]
    # 暗色块：靠沟一侧的长楔形，越往下越宽，到尖上占一半；存成带符号的距离，0 处是边界
    sd=t.get('sd',0); vv=q; wd=np.where(vv<.86,.44*sm(.42,.86,vv),.44+.10*sm(.86,1.,vv)); shd=np.ones(n); hl=np.full(n,float(t.get('hl',0)))
    for i in range(m+1):
        for j in range(K):
            k=i*K+j
            if k>=n: continue
            uv[k]=(us[j],q[i]); lay[k]=1 if j>=no else 0; ed=us[j] if sd<0 else 1-us[j]; shd[k]=(ed-wd[i])/.5+.0 if sd else 1; hl[k]=t.get('hl',0)
    if tip: uv[-1]=(.5,1); shd[-1]=0 if sd else 1
    shd=np.clip(shd,-1,1); ow=np.interp(uv[:,1],[0,.05,.14,.7,.93,1] if t.get('qs') else [0,.10,.24,.7,.93,1],[0,0,1,1,.6,0] if top else [1,1,1,1,.6,0]) if tip else np.interp(uv[:,1],[0,.9,1],[1,1,.8])
    sv=np.repeat(C[:,1],K)[:n].copy(); sv[-1]=C[-1,1]
    return dict(name=t['name'],V=V,F=F,uv=uv,under=lay,shd=shd,sd=sd,sw=t.get('sw',1.),hl=hl,CS=C[:,1],CP=g.p(C[:,0],C[:,1])+g.n(C[:,0],C[:,1])*((pk-T*.5)*MM)[:,None],ow=ow*(0 if t['name'][:2] in('颈侧','鬓垫') else .6 if st==7 else .8 if inner else 1),inner=t.get('ia',inner),grp=t['grp'],step=st,s=sv,K=K,m=m,no=no,W=Wm*MM)
def split(t,q,u,at,pt,pk,T,W,tilt,C,Wm,MM):
    """教程第 5 步：宽片末端劈成两三个尖。身体是一根管子，到劈口沿列分开，每个尖自己弯、自己收细、自己有厚度"""
    no=len(u); cols=[x[0] for x in sorted(t['split'])]; row={c:int(np.argmin(np.abs(q-v))) for c,v in t['split']}; ed=[0]+cols+[no-1]; m=len(q)-1; sd=t.get('sd',0)
    BK=sorted(set(cols)|{a+1 for a,b in zip(ed,ed[1:]) if b-a==2 and a in(0,)}|{b-1 for a,b in zip(ed,ed[1:]) if b-a==2 and b==no-1})
    f_=[pk-T+T*prof(x)+tilt(x) for x in u]; bk={c:pk-T-np.minimum(W*.07,3)*(1-u[c]**2)-.8*(W>1e-6)+tilt(u[c]) for c in BK}
    FP=[pt(at(x),f_[j],x) for j,x in enumerate(u)]; BP={c:pt(at(u[c]),bk[c],u[c]) for c in BK}; EC=[at(x) for x in u]
    V=[];UV=[];SV=[];UN=[];F=[]
    def add(p,uv,s,un): V.append(p); UV.append(uv); SV.append(s); UN.append(un); return len(V)-1
    fi={};bi={}
    def rng(a,b,i):                                   # 一圈：外面 a..b，再从里面回来；劈口处的列里外各一点
        o=[]
        for c in range(a,b+1):
            if (c,i) not in fi: fi[c,i]=add(FP[c][i],((u[c]+1)/2,q[i]),C[i,1],0)
            o.append(fi[c,i])
        for c in [c for c in BK[::-1] if a<=c<=b]:
            if (c,i) not in bi: bi[c,i]=add(BP[c][i],((u[c]+1)/2,q[i]),C[i,1],1)
            o.append(bi[c,i])
        return o
    def join(r0,r1): n=len(r0); F.extend((r0[j],r0[(j+1)%n],r1[(j+1)%n],r1[j]) for j in range(n))
    line=[]
    def prong(k,a,b,i0):
        tp=t['tips'][k]; pw=tp[3] if len(tp)>3 else 1.7; lf=tp[4] if len(tp)>4 else 0; mp=t.get('mp',7); z=np.linspace(0,1,mp+1)[1:]; r=1-(1-z)**1.25
        Ea,Eb=EC[a][i0],EC[b][i0]; P0=(Ea+Eb)/2; tip=np.array(tp[:2],float); dC=(C[i0]-C[max(0,i0-2)]); dC=dC/max(dC[1],1e-6); P1=P0+np.array([dC[0]*.8,1.])*.5*(tip[1]-P0[1])
        Cr=((1-r)**2)[:,None]*P0+(2*r*(1-r))[:,None]*P1+(r**2)[:,None]*tip; kk=np.maximum(0,1-r**pw); w0=np.linalg.norm(g.p(Ea[:1],Ea[1:])-g.p(Eb[:1],Eb[1:]))*1000; w=w0*kk; Tp=np.minimum(w*t.get('vol',.25)*1.15,t.get('cap',12)); fb=sm(0,.5,r)
        Hc=(f_[a][i0]+f_[b][i0])/2*.3+max(f_[c][i0] for c in range(a,b+1))*.7; ws=WS(Cr[:,0],Cr[:,1])-WS(P0[:1],P0[1:]); ext=ws+lf*sm(0,.4,r)+tp[2]*r**1.7
        side=[c for c in range(a,b+1)]; xs=np.linspace(-1,1,b-a+1); bc=[c for c in BK[::-1] if a<=c<=b]
        def P(c,x,own,h0): e=Cr+((Ea-P0)*max(0,-x)+(Eb-P0)*max(0,x))*kk[:,None]; e0=EC[c][i0]-P0; e=e+(e0-((Ea-P0)*max(0,-x)+(Eb-P0)*max(0,x)))*(kk*(1-fb))[:,None]; return pt_free(e,(1-fb)*h0+fb*own+ext)
        cp={}
        for c,x in zip(side,xs): cp[c]=P(c,x,Hc-Tp+Tp*prof(x),f_[c][i0])
        bp={c:P(c,xs[c-a],Hc-Tp-np.minimum(w*.07,2.5)*(1-xs[c-a]**2)-.7*(kk>0),bk[c][i0]) for c in bc}
        prev=rng(a,b,i0); n=len(prev); mu=sm(0,.4,r); vv=q[i0]+(1-q[i0])*r; q0=(u[a]+1)/2,(u[b]+1)/2
        uu=lambda c,x,i: ((u[c]+1)/2)*(1-mu[i])+((x+1)/2)*mu[i]
        for i in range(mp-1):
            cur=[add(cp[c][i],(uu(c,x,i),vv[i]),Cr[i,1],0) for c,x in zip(side,xs)]+[add(bp[c][i],(uu(c,xs[c-a],i),vv[i]),Cr[i,1],1) for c in bc]; join(prev,cur); prev=cur
        z_=add(pt_free(Cr[-1:],np.array([Hc+ext[-1]]))[0],(.5,1.),Cr[-1,1],0); F.extend((prev[j],prev[(j+1)%n],z_) for j in range(n)); line.append((Cr,pt_free(Cr,Hc-Tp*.5+ext)))
    def pt_free(e,h): p=g.p(e[:,0],e[:,1]); return p+g.n(e[:,0],e[:,1])*(np.asarray(h)*MM)[:,None]
    def grow(a,b,i,cs):                               # 从第 i 行往下；到这一组里最早的劈口就分开
        cs=[c for c in cs if a<c<b]; 
        if not cs: return prong(ed.index(a),a,b,i)
        c=min(cs,key=lambda c:row[c]); 
        for j in range(i,row[c]): join(rng(a,b,j),rng(a,b,j+1))
        grow(a,c,row[c],cs); grow(c,b,row[c],cs)
    grow(0,no-1,0,cols)
    V=np.array(V); UV=np.array(UV); f=np.array(F[(no+len(BK))*6+no//2]); nn=np.cross(V[f[1]]-V[f[0]],V[f[2]]-V[f[0]]); on=g.n(C[6:7,0],C[6:7,1])[0]
    if nn@on<0: F=[x[::-1] for x in F]
    n=len(V); v=UV[:,1]; e=.5+sd*(.5-UV[:,0]) if sd else np.ones(n); wd=np.where(v<.86,.44*sm(.42,.86,v),.44+.10*sm(.86,1.,v)); shd=np.clip((e-wd)/.5,-1,1) if sd else np.ones(n)
    Lc=max(line,key=lambda l:l[0][-1,1]); body=g.p(C[:,0],C[:,1])+g.n(C[:,0],C[:,1])*((pk-T*.5)*MM)[:,None]
    return dict(name=t['name'],V=V,F=F,uv=UV,under=np.array(UN,float),shd=shd,sd=sd,sw=t.get('sw',1.),hl=np.full(n,float(t.get('hl',0))),CS=np.r_[C[:,1],Lc[0][:,1]],CP=np.vstack([body,Lc[1]]),ow=np.interp(v,[0,.10,.24,.7,.93,1],[0,0,1,1,.6,0]),inner=t.get('ia',t.get('inner',0)),grp=t['grp'],step=t['step'],s=np.array(SV),K=no+len(BK),m=m,no=no,W=Wm*MM)
_tb={}
def btop(p):                                          # 头带上沿：斜平面和壳面的交线
    p=round(abs(float(p)),3)
    if p not in _tb:
        ss=np.linspace(.05,.9,400); P=g.p(np.full(400,p),ss); f=P[:,2]-1.581+BSL*(P[:,1]+.1143); k=np.argmax(f<0); _tb[p]=float(ss[k-1]+(ss[k]-ss[k-1])*f[k-1]/(f[k-1]-f[k]))
    return _tb[p]
BSL=2.1; BE=73.5                                     # BE 头带两端收在鬓发底下的角度
_bb={}
def bbot(p):                                          # 头带下沿在展开图上的 s
    if not _bb:
        b=band(); V=b['V'].reshape(-1,8,3)[:,5]; x=np.linspace(-BE,BE,len(V)); ss=np.linspace(.1,.9,300)
        for a_,v in zip(x,V): _bb[a_]=float(ss[np.argmin(np.linalg.norm(g.p(np.full(300,a_),ss)-v,axis=1))])
    k=sorted(_bb); return float(np.interp(p,k,[_bb[i] for i in k]))
def band():
    """头带：沿头围一直延到耳后，垂直方向宽度处处 38.5 毫米（正面看约 28），两端藏在鬓发下面"""
    N_=48; ph=np.linspace(-BE,BE,N_+1); top=btop; WD=.0385
    w=np.array([0,.06,.35,.65,.94,1.]); hh=np.array([.0,2.6,3.2,3.2,2.6,.0]); V=[];uv=[]
    P0=lambda p,s:g.p(np.array([float(p)]),np.array([float(s)]))[0]
    for i,p in enumerate(ph):
        s0=float(top(abs(p))); T=P0(p+.5,float(top(abs(p+.5))))-P0(p-.5,float(top(abs(p-.5)))); T/=np.linalg.norm(T)
        s1=s0+.1
        for _ in range(8):                             # 沿母线往下走到离上沿垂直距离正好一个带宽
            D=P0(p,s1)-P0(p,s0); s1=s0+(s1-s0)*WD/np.linalg.norm(D-T*(D@T))
        s=s0+(s1-s0)*w; e=np.full(6,p); P=g.p(e,s); N=g.n(e,s); n=N.mean(0); n/=np.linalg.norm(n)
        a,b=P[0],P[-1]; Q=a+(b-a)*w[:,None]; bow=((P-Q)@n)[:,None]*n*.75; sink=-13*np.clip((abs(p)-64.5)/11,0,1)**1.2
        Q=Q+bow+n*((BL+hh+sink-np.array([1.8,1.4,.6,0,0,0]))*MM)[:,None]; V+=list(Q); V.append(Q[4]-n*.0045); V.append(Q[1]-n*.0045); uv+=[(x,i/N_) for x in w]+[(.9,i/N_),(.1,i/N_)]
    K=8;F=[(i*K+j,i*K+(j+1)%K,(i+1)*K+(j+1)%K,(i+1)*K+j) for i in range(N_) for j in range(K)]; V=np.array(V)
    F+=[(0,7,1),(1,7,6),(1,6,4),(1,4,3),(1,3,2),(4,6,5)]; b=N_*K; F+=[tuple(b+x for x in f[::-1]) for f in F[-6:]]; k0=K*(N_//2)+2; nn=np.cross(V[F[k0][1]]-V[F[k0][0]],V[F[k0][2]]-V[F[k0][0]])
    if nn[1]>0: F=[f[::-1] for f in F]
    n=len(V); return dict(name='头带',V=V,F=F,uv=np.array(uv),under=np.zeros(n),ow=np.ones(n),inner=0,grp='head',step=8,s=np.zeros(n),K=K,m=N_,col=(.95,.95,.95))
def crown():
    """头顶底片：一整块光滑的顶，垫在各片根部底下，补缝，也给头顶一条连续的外轮廓线"""
    ph=np.linspace(-180,180,61)[:-1]; m=12; V=[];uv=[];ow=[]
    for p in ph:
        e=min(.33,(btop(p)-.004) if abs(p)<72 else .33); e=e if abs(p)>=80 or abs(p)<72 else .33; sv=np.linspace(0,1,m)*e; E=np.stack([np.full(m,p),sv],1); P=g.p(E[:,0],sv); N=g.n(E[:,0],sv)
        b_=sm(.0,.10,sv)[:,None]; N=np.array([0,0,1.])*(1-b_)+N*b_; N/=np.linalg.norm(N,axis=1,keepdims=True)
        P=P+N*((1.0-3.6*sm(.35,.85,np.linspace(0,1,m))-4.0*np.exp(-(P[:,0]/.017)**2)*(1-np.clip((sv-.05)/.08,0,1) if abs(p)>85 else 1))*MM)[:,None]; V+=list(P); uv+=[(p/360+.5,x) for x in np.linspace(0,1,m)]; ow+=list(np.interp(np.linspace(0,1,m),[0,.6,1],[1,1,.0])) if abs(p)>72 else [0,.0,.7]+[1]*(m-5)+[.5,0]
    n_=len(ph); F=[(i*m+j,((i+1)%n_)*m+j,((i+1)%n_)*m+j+1,i*m+j+1) for i in range(n_) for j in range(m-1)]; V=np.array(V); f=F[(m-1)*15+5]; nn=np.cross(V[f[1]]-V[f[0]],V[f[2]]-V[f[0]])
    if nn@(V[f[0]]-np.array([0,0,1.45]))<0: F=[f[::-1] for f in F]
    n=len(V); return dict(name='头顶底片',V=V,F=F,uv=np.array(uv),under=np.zeros(n),ow=np.array(ow),inner=0,grp='head',step=6,s=np.zeros(n),K=m,m=n_,col=(.55,.45,.3))
def rootline():
    """中分处两三笔短的发根线：小细片，建模时投到头发表面上"""
    o=[]
    for i,(x0,y0,x1,y1,w) in enumerate(((-.005,-.072,-.024,-.0815,4.6),(.006,-.0755,.0215,-.083,4.0),(-.004,-.048,-.015,-.053,2.2))):
        V=[]; m=8; uv=[]
        for k in range(m+1):
            u=k/m; h=w*MM*max(.02,np.sin(np.pi*u))**.8*.5; x=x0+(x1-x0)*u; y=y0+(y1-y0)*u+.0025*np.sin(np.pi*u); V+=[[x,y-h,0],[x,y+h,0]]; uv+=[[0,u],[1,u]]
        F=[(2*k,2*k+1,2*k+3,2*k+2) for k in range(m)]; V=np.array(V); f=F[3]
        if np.cross(V[f[1]]-V[f[0]],V[f[2]]-V[f[0]])[2]<0: F=[q[::-1] for q in F]
        n=len(V); o.append(dict(name='发根线_%d'%(i+1),V=V,F=F,uv=np.array(uv),under=np.ones(n),shd=-np.ones(n),ow=np.zeros(n),inner=0,grp='head',step=7,s=np.zeros(n),K=2,m=m,proj=1,col=(.3,.2,.1)))
    return o
BL=1.6
def cap():
    ph=np.linspace(-180,180,37)[:-1]; end=PC([0,60,75,88,100,115,140,180],[.27,.33,.45,.54,.57,.70,.76,.77]); r=np.linspace(.01,1,9); V=[];uv=[]
    for p in ph:
        s=end(abs(p))*r; V+=list(g.p(np.full(9,p),s)); uv+=[(p/360+.5,x) for x in r]
    F=[(i*9+j,((i+1)%36)*9+j,((i+1)%36)*9+j+1,i*9+j+1) for i in range(36) for j in range(8)]; V=np.array(V); f=F[5]; nn=np.cross(V[f[1]]-V[f[0]],V[f[2]]-V[f[0]])
    if nn@(V[f[0]]-np.array([0,0,1.45]))<0: F=[f[::-1] for f in F]
    n=len(V); return dict(name='衬底',V=V,F=F,uv=np.array(uv),under=np.zeros(n),ow=np.zeros(n),inner=1,grp='head',step=6,s=np.zeros(n),K=9,m=36,cap=1,col=(.12,.12,.12))
def chains(S):
    """每束一条骨链；节点取主束中线上的点，前三成跟 head"""
    D={x['name']:x for x in S}; own={}; out={}
    for c,(n,main,fol,st,dr,gv,ra) in table.CH.items():
        if main not in D: continue
        x=D[main]; sv=x['CS']; a,b=sv[0],sv[-1]; fx=a+.30*(b-a); no=np.linspace(fx,b,n+1); pts=np.stack([np.interp(no,sv,x['CP'][:,k]) for k in range(3)],1)
        out[c]=dict(s=no,p=pts,par=dict(stiffness=st,drag=dr,gravity=gv,radius=ra),n=n,main=main,fol=fol)
        own[main]=(c,1.); own.update({f:(c,table.AMP.get(f,.5 if f[:2]=='短发' else 1.)) for f in fol})
    return out,own
HOST={'碎_左1':'hp_sideL_01','碎_右1':'hp_sideR_01','鬓右_短':'hp_lockR_02','鬓左_短':'hp_lockL_02'}
def weights(x,CHN,own):
    n=len(x['V']); v=x['s']
    if x['name'] not in own: return {'head':np.ones(n)}
    c,amp=own[x['name']]; h=CHN[c]; N=h['s']; k=h['n']; seg=N[1]-N[0]; w=[]
    r=sm(N[0]-.02,N[0]+.6*seg,v)                      # 离开 head 的过渡
    for j in range(k):
        up=np.ones(n) if j==0 else sm(N[j]-.4*seg,N[j]+.4*seg,v); dn=np.zeros(n) if j==k-1 else sm(N[j+1]-.4*seg,N[j+1]+.4*seg,v); w.append(up-dn if j<k-1 else up)
    W={'%s_%d'%(c,j+1):amp*r*np.clip(w[j],0,1) for j in range(k)}; 
    if x['name'] in HOST:                             # 碎发：贴着主束的那段跟主束的骨链走，离开以后才听自己的，摆起来不会从主束里戳出来
        C2=CHN[HOST[x['name']]]; y=dict(x,name='_host'); H=weights(y,CHN,{'_host':(HOST[x['name']],1.)}); H.pop('head'); a,b=v.min(),v.max(); t=sm(a+.45*(b-a),a+.85*(b-a),v); W={k:z*t for k,z in W.items()}
        for k,z in H.items(): W[k]=W.get(k,0)+z*(1-t)
    W['head']=1-sum(W.values()); return W
def bones(CHN):
    import json; R=lambda p:[round(float(z),4) for z in p]; web=lambda p:[round(float(p[0]),4),round(float(p[2]),4),round(float(-p[1]),4)]
    for h in CHN.values():                            # 碰撞半径不超过静止时离头的距离，免得一开始就被顶开
        dm=min(min(np.linalg.norm(p-np.array(c))-r for c,r in (((0,-.020,1.468),.117),((0,-.055,1.385),.095))) for p in h['p'][1:]); h['par']['radius']=round(float(max(.003,min(h['par']['radius'],dm-.001))),4); h['dm']=dm
    print('静止离头最近(mm)',{c:round(h['dm']*1000,1) for c,h in CHN.items() if h['dm']<.008})
    o={}
    for c,h in CHN.items():
        o[c]=dict(parent='head',main=h['main'],follow=h['fol'],**h['par'],max_angle=table.MAXA.get(c,table.MAXA.get(c.split('_')[1].rstrip('LR'),35)),max_angle_in=table.MAXI.get(c),nodes=[dict(name='%s_%d'%(c,j+1),parent='head' if j==0 else '%s_%d'%(c,j),blender=dict(head=R(h['p'][j]),tail=R(h['p'][j+1])),web=dict(head=web(h['p'][j]),tail=web(h['p'][j+1]))) for j in range(h['n'])])
    B=lambda n,b,r,a,e=None: dict(name=n,bone=b,type='capsule' if e else 'sphere',radius=r,blender=dict(a=a,b=e) if e else dict(center=a),web=dict(a=web(a),b=web(e)) if e else dict(center=web(a)))
    col=[B('颅','head',.117,[0,-.020,1.468]),B('脸颊','head',.095,[0,-.055,1.385]),B('颈','neck',.043,[0,-.005,1.30],[0,.008,1.215]),B('左肩','chest',.042,[.050,.012,1.196],[.108,.012,1.178]),B('右肩','chest',.042,[-.050,.012,1.196],[-.108,.012,1.178])]
    json.dump(dict(说明='blender 为 Blender 世界坐标（Z 上，脸朝 -Y，米），web 为网页坐标 (x,z,-y)。stiffness 每步拉回静止姿势的比例，drag 速度衰减，gravity 相对重力，radius 碰撞半径（米），max_angle 整条链相对静止姿势允许的最大摆角（度），max_angle_in 往脸中线方向的单独限位（度，空为不限）。都是起步值，肩和颈按规范的身体尺寸估计，身体做好后再对',骨数=sum(len(v['nodes']) for v in o.values()),chains=o,colliders=col),open('bones.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
def allstr(upto=9):
    S=[strand(t) for t in table.T if t['step']<=upto]+([cap(),crown()] if upto>=6 else [])+(rootline() if upto>=7 else [])+([band()] if upto>=8 else [])
    import smooth; return smooth.refine(S) if upto>=7 else S
def capshell():
    ph=np.linspace(-180,180,49)[:-1]; t=np.linspace(.004,1,17); V=[];uv=[]
    for p in ph:
        e=(.6 if abs(p)<62 else 1.); V+=list(g.p(np.full(17,p),t*e)); uv+=[(p/360+.5,x) for x in t]
    F=[(i*17+j,i*17+j+1,((i+1)%48)*17+j+1,((i+1)%48)*17+j) for i in range(48) for j in range(16)]; n=len(V); V=np.array(V); f=F[5]; nn=np.cross(V[f[1]]-V[f[0]],V[f[2]]-V[f[0]])
    if nn@(V[f[0]]-np.array([0,0,1.45]))<0: F=[f[::-1] for f in F]
    return [dict(name='发帽',V=V,F=F,uv=np.array(uv),under=np.zeros(n),ow=np.ones(n),inner=0,grp='head',step=2,s=np.zeros(n),K=17,m=48,col=(.8,.6,.3))]
def flat():                                          # 分区：只留从中分线下来的大片，贴在壳面上不分前后、不加厚
    o=[]
    for t in table.T:
        if t['step'] in(4,5,6) and not t.get('inner') and '尖' not in t['name'] and '弧' not in t['name'] and '耳' not in t['name']: o.append(strand({k:v for k,v in dict(t,lift=0,vol=.02,fl=0,arc=0).items() if k not in('tips','split')}))
    return o
if __name__=='__main__':
    a=sys.argv[1] if len(sys.argv)>1 else '9'; S=capshell() if a=='2' else flat() if a=='3' else allstr(int(a)); tri=sum(sum(len(f)-2 for f in s['F']) for s in S); 
    CHN,own=chains(S)
    for x in S:
        x['wt']=weights(x,CHN,own)
        if x['name'] in table.COL: x['col']=table.COL[x['name']]
    if a=='9': bones(CHN); print(len(CHN),'条链',sum(h['n'] for h in CHN.values()),'根骨')
    print(len(S),'片',tri,'三角面'); pickle.dump(S,open('tmp/strands.pkl','wb'))
