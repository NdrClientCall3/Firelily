# 百褶裙（教程 C）：俯视一个 Z 形褶 → 绕腰复制 18 个 → 往下挤到裙摆 → 腰头
import numpy as np
import fit
N=18; NR=34; WB=fit.REF['band']; ZW,ZH=WB[0],fit.REF['skirt_z']
# 外轮廓：正面半宽照原图 03（腰 104、摆 203 毫米），前后深按身体截面起、到摆 136；身体更粗的地方自动让开
_t=[0,.12,.25,.5,.75,1]; Zs=[ZW+(ZH-ZW)*t for t in _t]; _w,_f,_b=fit.sec(ZW); _w=max(_w+.007,fit.REF['band_w']); _c=(_f+_b)/2; _d=(_b-_f)/2+.007
_k=lambda a,b,sh:[a+(b-a)*x for x in sh]; _s=[0,.16,.31,.59,.83,1.0]
FL,H1=1.14,.017            # 模拟前的摆比成品放大（下垂后会收拢到原图宽度）；摆处一层褶的间距
def conf(flare=FL,h1=H1):
    global A,BF,BB,CY,H1,_T
    A=_k(_w,fit.REF['skirt_w']*flare,_s); BF=_k(_d,.136*flare,_s); BB=_k(_d,.136*flare,_s); CY=_k(_c,-.036 if fit.OLD else fit._h['c'][1],_s); H1=h1; _T=None
conf()
SEG=(8,4,4)                         # 褶面、折回、压在下面 的格数
_H=fit._h
def _table(n=360):
    """每个高度、方向上的外圈半径：S 图轮廓 与 身体凸包+间隙+两层褶 取大，再上下、左右抹顺"""
    global _T
    zz=np.linspace(ZW,ZH,60); a=np.linspace(-np.pi,np.pi,n+1); c=np.array(_H['c'],float); R=[]; Q=[]
    for z in zz:
        t=(ZW-z)/(ZW-ZH); p,_=ring0(z); q=p-c; b=np.unwrap(np.arctan2(q[:,0],-q[:,1])); o=np.argsort(b); R.append(np.interp(a,b[o],np.linalg.norm(q,axis=1)[o]))
        i=np.interp(z,_H['z'],np.arange(len(_H['z']))); k=int(i); w=i-k; h=_H['r'][k]*(1-w)+_H['r'][min(k+1,len(_H['z'])-1)]*w; h=np.interp(a,_H['th'],h); Q.append(.5*(h+h[::-1])+.0062+.0028*min(1,t*5)+np.maximum(2*(.0012+H1*min(t,.45)),WH*1.2*np.clip((t-.3)/.6,0,1)))
    R,Q=np.array(R),np.array(Q); E=Q.copy()
    for k in range(1,8): E[k:]=np.maximum(E[k:],Q[:-k]-.0015*k); E[:-k]=np.maximum(E[:-k],Q[k:]-.0015*k)
    M=np.maximum(R,E)
    for _ in range(24):
        x=np.c_[M[:,-3:-1],M,M[:,1:3]]; M=sum(x[:,k:k+n+1] for k in range(5))/5
        x=np.r_[M[:1]*2-M[1:2],M,M[-1:]*2-M[-2:-1]]; M=.25*x[:-2]+.5*x[1:-1]+.25*x[2:]
        if _<21: M=np.maximum(M,E)
    _T=(zz,a,M,c); print('外圈比身体最小余量 %.1f mm'%((M-Q).min()*1e3))
def ring(z,n=2400):
    if _T is None: _table()
    zz,a,M,c=_T; i=np.clip(np.interp(-z,-zz,np.arange(len(zz))),0,len(zz)-1); k=min(int(i),len(zz)-2); w=i-k; m=M[k]*(1-w)+M[k+1]*w
    b=np.linspace(-np.pi,np.pi,n+1); r=np.interp(b,a,m); p=c+np.stack([r*np.sin(b),-r*np.cos(b)],1); return p,np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
def ring0(z,n=2400):
    f=lambda t:np.interp(z,Zs[::-1],t[::-1]); a,bf,bb,cy=f(A),f(BF),f(BB),f(CY); t=np.linspace(-np.pi,np.pi,n+1); e=.87
    c,s=np.sign(np.cos(t))*np.abs(np.cos(t))**e,np.sign(np.sin(t))*np.abs(np.sin(t))**e
    p=np.stack([a*s,cy-np.where(c>0,bf,bb)*c],1); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; return p,L
def at(p,L,u):
    x=(u%1)*L[-1]; q=np.stack([np.interp(x,L,p[:,k]) for k in(0,1)],1); h=1e-3*L[-1]
    g=np.stack([np.interp((x+h)%L[-1],L,p[:,k])-np.interp((x-h)%L[-1],L,p[:,k]) for k in(0,1)],1); g/=np.linalg.norm(g,axis=1)[:,None]; return q,np.stack([g[:,1],-g[:,0]],1)
def smooth_prof():
    global Zs,A,BF,BB,CY
    if len(Zs)>6: return
    z=np.linspace(ZW,ZH,40); X=np.array(Zs[::-1])
    def g(t):
        y=np.array(t[::-1]); m=np.gradient(y,X); k=np.clip(np.searchsorted(X,z,'right')-1,0,len(X)-2); h=X[k+1]-X[k]; s=(z-X[k])/h
        return list((2*s**3-3*s*s+1)*y[k]+(s**3-2*s*s+s)*h*m[k]+(-2*s**3+3*s*s)*y[k+1]+(s**3-s*s)*h*m[k+1])
    A,BF,BB,CY=g(A),g(BF),g(BB),g(CY); Zs=list(z)
OPEN=(.30,.95); WH=.019; VAR=.13                      # 从哪一段开始打开、全开；摆边波浪深；褶宽褶深的差别
_rg=np.random.RandomState(5); WD=1+VAR*(_rg.rand(N)*2-1); WD/=WD.sum(); ED=np.r_[0,np.cumsum(WD)]; HV=1+.28*(_rg.rand(N)*2-1); LV=.10*(_rg.rand(N)*2-1)
def pleat(t,i=0):
    """t：0 腰 1 摆。上段是压平的 Z 形褶，往下转开成圆顺的波浪；布的总长不变，只是折痕松开。返回 (沿圈位置 0..1, 离外圈的深度)"""
    a,b,c=SEG; d=.46-.10*t; h=.0012+H1*min(t,.45)
    F,B,C=np.linspace(0,1,a+1),np.linspace(0,1,b+1),np.linspace(0,1,c+1)
    Z=np.r_[np.stack([F,h*(1-F)],1)[:-1],np.stack([1-d*B,h*2*B],1)[:-1],np.stack([1-d+d*C,h*2-h*C],1)[:-1]]
    H=WH*HV[i]; m=.70+LV[i]                                       # 打开后：宽而圆的面，窄一点的谷
    face=np.stack([F*m,H*(.62*np.maximum(0,1-F/.42)**2+.10*np.sin(np.pi*F)*0+.30*np.maximum(0,(F-.72)/.28)**2)],1)
    wall=np.stack([m+(.81-m)*B,H*(.30+.70*np.sin(B*np.pi/2))],1); back=np.stack([.81+.19*C,H*(1-.38*C**1.6)],1)
    O=np.r_[face[:-1],wall[:-1],back[:-1]]
    w=np.clip((t-OPEN[0])/(OPEN[1]-OPEN[0]),0,1); w=w*w*(3-2*w); w=w*(1+.25*LV[i]/.10*(1-w)); return Z*(1-w)+O*w
def build():
    smooth_prof(); V=[]; k=sum(SEG)
    for r in range(NR+1):
        t=r/NR; z=ZW+(ZH-ZW)*t; p,L=ring(z); q=[pleat(t,i) for i in range(N)]; u=np.concatenate([ED[i]+q[i][:,0]*WD[i] for i in range(N)]); d=np.concatenate([q[i][:,1] for i in range(N)])
        c,n=at(p,L,u+.5/N); V.append(np.c_[c-n*d[:,None]*(1 if n[0]@(c[0]-[0,fit._h['c'][1]])>0 else -1),np.full(len(c),z)])
    V=np.array(V); m,w=V.shape[:2]; I=np.arange(m*w).reshape(m,w); J=np.roll(I,-1,1)
    F=np.stack([I[:-1],I[1:],J[1:],J[:-1]],-1).reshape(-1,4); return V.reshape(-1,3),F,I
def valley():
    """褶谷的暗：往下越打开，谷里露出来的面越宽，按原图 03 从裙长一半处往下暗下去"""
    a,b,c=SEG; q=np.r_[np.zeros(a),np.linspace(.35,1,b),np.linspace(1,.15,c+1)[1:]]; t=np.arange(NR+1)/NR; w=np.clip((t-.42)/.35,0,1); return (w[:,None]*np.tile(q,N)[None]*.5).ravel()
def band(th=.0022,nz=4,n=96,inset=0):
    """腰头：上下边有厚度的一圈"""
    p,L=ring(ZW); u=np.arange(n)/n; c,nn=at(p,L,u); s=1 if nn[0]@(c[0]-[0,fit._h['c'][1]])>0 else -1; nn=nn*s
    prof=[(-th,WB[0])]+[(.0006,z) for z in np.linspace(*WB,nz+1)]+[(-th,WB[1])]
    P=np.array([np.c_[c+nn*(o-inset),np.full(n,z)] for o,z in prof]); I=np.arange(len(prof)*n).reshape(-1,n); I=np.r_[I,I[:1]]; J=np.roll(I,-1,1)
    return P.reshape(-1,3),np.stack([I[:-1],J[:-1],J[1:],I[1:]],-1).reshape(-1,4)
