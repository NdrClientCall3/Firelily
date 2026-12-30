# 五官：眼白、眼白影、虹膜、高光、睫毛、双眼皮线、眉、嘴线、鼻影。表里都是正面图像素 (u,v)，深度贴脸面
import sys,os; sys.path[:0]=['steps','tools','.']
import numpy as np, cc
from scipy.interpolate import LinearNDInterpolator, CubicSpline, PchipInterpolator
# ---------------- 可调表 ----------------
EYE=dict(R=70.,yaw=20.,pitch=2.,cx=76.,cz=164.,gap=1.8, a=25.2,b=28.8,conc=1.2)     # 眼珠球、虹膜半宽半高
LASH_IN=(244.6,428.2)                                                             # 内端尖
LASH_UP=[(1,255.5,414.6),(2,267,407.3),(3,284,403.9),(4,305,404.3),(5,324.5,409.3),(6,346,423.8)]   # (眼眶环号, u, v)
LASH_TAIL=[(6.35,338.5,430.3),(6.7,332.8,437.5),(7.1,326.2,447.5)]
CREASE=[(251.5,404,0),(256,400,1.3),(264,396.6,1.7),(274,395,1.5),(284,394.8,1.1),(297,396.8,0)]
BROW=[(246.5,363.8,0),(251,361,2.4),(261,358.6,3.4),(275,357.6,3.6),(290,358.6,3.2),(305,361.8,2.5),(320,366.6,1.6),(337,374,0)]
MOUTH=[(212.8,537.3,0),(215.5,537,1.4),(220,537.3,1.8),(224.5,538.2,1.6),(229,539.8,0)]
NOSE=[(-1.3,473),(-4,475.8),(-7.3,480.5),(-6.9,484),(-3.8,487),(-1.4,487.4),(-.6,483.5),(-.6,477)]
NOSELINE=[(207.6,482.5,0),(207.4,485,1.3),(207.4,488,1.4),(207.6,491,0)]
SHADE=[(.15,0),(1,6.5),(2,10),(3,10),(4,10),(5,11),(5.6,10),(6.1,5)]                  # 眼白影：环号、往下的深度
e=lambda a,b:'|'.join(sorted((a,b)))
class Head:
    def __init__(s,path='steps/step14.npz'):
        d=np.load(path); s.n=[str(x) for x in d['names']]; s.P=d['P']; s.F=[[int(v) for v in f if v>=0] for f in d['F']]; s.I={x:i for i,x in enumerate(s.n)}
        cen=[i for i in range(len(s.n)) if s.P[i,0]==0]; s.S=cc.Surf(len(s.n),s.F,cen,2); V=s.S.pos(s.P); s.V=V
        inner=lambda x:any(q.split(':')[-1][:1] in 'hgp' and q.split(':')[-1][1:2].isdigit() or q.split(':')[-1].startswith('pc') for q in x.replace('F:','').replace('|','/').split('/'))
        s.inner=inner; ears=('q','k','o','ie','ve','ae','ye','yc'); s.isear=lambda x:any(any(q.startswith(t) and (q[len(t):] or 'x')[0].isdigit() or q in('yca','ycb') for t in ears) for q in x.replace('F:','').replace('|','/').split('/'))
        # 正面皮肤深度：半边面细分两次后，去掉眼缘内壁、口腔、耳朵
        bad=[i for i,f in enumerate(s.F) if any(inner(s.n[v]) or s.isear(s.n[v]) for v in f)]; bad=set(bad); nf=len(s.F); keep=[]
        for i in range(2*nf):
            if i%nf in bad: continue
            keep+=range(i*16,i*16+16)
        G=s.S.F[keep]; Fn=s.S.fnormal(V)[keep]; k=Fn[:,1]>.12*np.linalg.norm(Fn,axis=1); u=np.unique(G[k]); s.sk=LinearNDInterpolator(V[u][:,[0,2]],V[u][:,1])
        def lim(name): return V[s.I[name]]            # 控制点落在曲面上的位置
        R=[]; 
        for i in range(12): R+= [lim('l%d'%i),lim(e('l%d'%i,'l%d'%((i+1)%12)))]
        R=np.array(R); s.lid=CubicSpline(np.arange(25)/2,np.vstack([R,R[:1]]),bc_type='periodic')
        R=[]
        for i in range(12): R+= [lim('g%d'%i),lim(e('g%d'%i,'g%d'%((i+1)%12)))]
        s.rim=np.array(R)
    def skin(s,x,z): return s.sk(np.asarray(x,float),np.asarray(z,float))
uv=lambda u,v:(np.asarray(u,float)-207.5,600-np.asarray(v,float))
def tube(A,M,B,K,tip0=True,tip1=True):
    """四点截面的实体条；两端收成一点"""
    n=len(A); V=[];F=[]; idx=[]
    for i in range(n):
        if (i==0 and tip0) or (i==n-1 and tip1): idx.append([len(V)]*4); V.append((A[i]+B[i])/2)
        else: idx.append([len(V)+k for k in range(4)]); V+= [A[i],M[i],B[i],K[i]]
    for a,b in zip(idx,idx[1:]):
        for k in range(4):
            q=[a[k],a[(k+1)%4],b[(k+1)%4],b[k]]; u=[]; [u.append(x) for x in q if x not in u]; F.append(u)
    for q,r in ((idx[0],1),(idx[-1],-1)):
        if len(set(q))==4: F.append(q[::r])
    return np.array(V),F
def strip(h,tab,lift=.5,hgt=.8,m=6,side=1):
    """贴脸面的收尖细条，表 (u,v,宽)"""
    t=np.array(tab,float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(t[:,:2],axis=0).T))]; q=np.linspace(0,d[-1],(len(t)-1)*m+1); C=CubicSpline(d,t[:,:2])(q); W=np.clip(PchipInterpolator(d,t[:,2])(q),0,None)
    D=np.gradient(C,axis=0); D/=np.linalg.norm(D,axis=1,keepdims=True); N=np.stack([-D[:,1],D[:,0]],1); r=[]
    for o,l in ((.5,lift),(0,lift+hgt),(-.5,lift),(0,-1.)):
        x,z=uv(*(C+N*W[:,None]*o).T); r.append(np.stack([x,h.skin(x,z)+l*np.minimum(1,.4+W/2),z],1))
    return tube(*r)
def lash(h,sub=3):
    s0=.42; sU=np.array([s0]+[a for a,_,_ in LASH_UP]); U=np.array([LASH_IN]+[(b,c) for _,b,c in LASH_UP],float); up=CubicSpline(sU,U)
    sT=np.array([6.]+[a for a,_,_ in LASH_TAIL]); tl=PchipInterpolator(sT,np.array([U[-1]]+[(b,c) for _,b,c in LASH_TAIL],float))
    s=np.r_[s0,np.arange(4,6*2*sub+1)/(2*sub),np.linspace(6,sT[-1],3*sub+1)[1:]]; A=[];M=[];B=[];K=[]
    kU=(s<=6.)
    for q,k in zip(s,kU):
        lo=h.lid(q).copy(); ou=up(q) if k else tl(q); x,z=uv(*ou); sk=float(h.skin(x,z)); fT=lo[1]
        w=np.clip((x-120)/16,0,1); f=(1-w)*(sk+.6)+w*(sk*.45+fT*.55)
        if not np.isfinite(f): f=fT
        b=np.array([float(x),f,float(z)])
        if q==s0 or q==sT[-1]: lo=b.copy()
        a=lo+np.array([0,.5,0.]); c=np.array([0,0,-.7]); a=a+(np.array([0,1.,-1.7]) if k else np.array([-1.7*np.clip((q-6)*2.5,0,1),.8,-1.7*(1-np.clip((q-6)*2.5,0,1))]))*min(1,(q-s0)*2)*(1 if k else np.clip((sT[-1]-q)*2,0,1))
        m=(a*.5+b*.5); m[1]=max(a[1],b[1])*.6+min(a[1],b[1])*.4+min(2.2,.25*np.hypot(*(a-b)[[0,2]])); bk=(a*.5+b*.5); bk[1]=min(a[1],b[1])-1.2
        A.append(a);M.append(m);B.append(b);K.append(bk)
    V,F=tube(A,M,B,K); return V,F,s
class Eye:
    def __init__(s,h):
        E=EYE; y,p=np.radians(E['yaw']),np.radians(E['pitch']); s.n=np.array([np.sin(y)*np.cos(p),np.cos(y)*np.cos(p),np.sin(p)]); s.r=np.array([np.cos(y),-np.sin(y),0]); s.u=np.cross(s.r,s.n); s.u*=np.sign(s.u[2])
        R=E['R']; a,b=E['a'],E['b']; D=np.sqrt(R*R-((a+b)/2)**2); s.D=D; c=np.array([E['cx'],0,E['cz']])-s.n*np.array([D,D,D]); 
        q=h.lid(np.linspace(0,12,97)[:-1]); q=q[(q[:,0]<113)]; g=R*R-(q[:,0]-c[0])**2-(q[:,2]-c[2])**2; k=g>0; s.c=c.copy(); s.c[1]=(q[k,1]-E['gap']-np.sqrt(g[k])).min(); s.h=h; s.E=E
        rim=h.rim; X=rim-rim.mean(0); s.m=rim.mean(0); B=np.c_[np.ones(24),X[:,0],X[:,2],X[:,0]**2,X[:,2]**2]; s.q=np.linalg.lstsq(B,rim[:,1],rcond=None)[0]; s.res=rim[:,1]-B@s.q
        s.ang=np.arctan2(X[:,2],X[:,0]); s.rad=np.hypot(X[:,0],X[:,2])
    def white(s,x,z):
        x=np.asarray(x,float)-s.m[0]; z=np.asarray(z,float)-s.m[2]; a=np.arctan2(z,x); o=np.argsort(s.ang); A=np.r_[s.ang[o]-2*np.pi,s.ang[o],s.ang[o]+2*np.pi]; rr=np.interp(a,A,np.tile(s.rad[o],3)); re=np.interp(a,A,np.tile(s.res[o],3)); t=np.minimum(1,np.hypot(x,z)/rr)
        f=np.stack([np.ones_like(x),x,z,x*x,z*z],-1)@s.q-3.5*(1-t*t)+re*t**4
        X,Z=x+s.m[0],z+s.m[2]                                    # 眼白必须一直在虹膜后面，视线转到头也不穿
        for dx,dz in ((0,0),(8,0),(-8,0),(0,5),(0,-5),(6,4),(-6,4)):
            rot=lambda v:(lambda q:q/np.linalg.norm(q)*np.linalg.norm(v))(v+np.array([dx,0,dz])); o=s.c+rot(s.n*s.D); n=(o-s.c)/s.D
            pl=o[1]-((X-o[0])*n[0]+(Z-o[2])*n[2])/n[1]; r=np.hypot((X-o[0])/s.E['a'],(Z-o[2])/s.E['b']); f=np.minimum(f,pl-s.E['conc']-1.3+40*np.maximum(0,r-1.06)**1.5)
        return f
    def bowl(s,rings=12):
        n=72; rim=CubicSpline(np.arange(25),np.vstack([s.h.rim,s.h.rim[:1]]),bc_type='periodic')(np.arange(n)/n*24); V=[];F=[]
        for i in range(rings):
            t=1-i/rings
            for p in rim: x,z=s.m[0]+(p[0]-s.m[0])*t,s.m[2]+(p[2]-s.m[2])*t; V.append((x,float(s.white(x,z)) if i else p[1],z))
        V.append((s.m[0],float(s.white(s.m[0],s.m[2])),s.m[2]))
        for i in range(rings-1):
            for k in range(n): F.append([i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k])
        for k in range(0,n,2): F.append([(rings-1)*n+k,(rings-1)*n+k+1,(rings-1)*n+(k+2)%n,len(V)-1])
        return np.array(V),F
    def shade(s,m=65):
        t=np.array(SHADE); q=np.linspace(t[0,0],t[-1,0],m); d=PchipInterpolator(t[:,0],t[:,1])(q); L=s.h.lid(q); V=[];F=[]
        for i in range(m):
            for k,w in enumerate((-4,-2,0,.5,1)): x=L[i,0]; z=L[i,2]-(w if w<0 else w*d[i]); V.append((x,z))
        V=np.array(V); f=s.white(V[:,0],V[:,1])+.8; V=np.stack([V[:,0],f,V[:,1]],1)
        for i in range(m-1):
            for k in range(4): a=i*5+k; F.append([a,a+1,a+6,a+5])
        return V,F
    def disc(s,x,y,lift=0.):
        """虹膜平面坐标 (x,y)，单位像素 -> 空间；中间微凹"""
        r2=np.minimum(1,(np.asarray(x)/s.E['a'])**2+(np.asarray(y)/s.E['b'])**2); return s.c+s.n*(s.D+lift-s.E['conc']*(1-r2))[...,None]+s.r*np.asarray(x)[...,None]+s.u*np.asarray(y)[...,None]
    def iris(s,n=72,rings=6):
        t=np.arange(n)/n*2*np.pi; c,q=np.cos(t),np.sin(t); p=2/2.35; X=s.E['a']*np.sign(c)*np.abs(c)**p; Y=s.E['b']*np.sign(q)*np.abs(q)**p; Y=np.where(Y<0,np.maximum(Y,-s.E['b']*.955),Y); X=X*(1-.17*np.clip(-Y/s.E['b'],0,1)**1.6)
        V=[];F=[];U=[]
        for i in range(rings): k=1-i/rings; V.append(s.disc(X*k,Y*k)); U.append(np.stack([X*k,Y*k],1))
        V=np.concatenate(V+[s.disc(np.zeros(1),np.zeros(1))]); U=np.concatenate(U+[np.zeros((1,2))])
        for i in range(rings-1):
            for k in range(n): F.append([i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k])
        for k in range(0,n,2): F.append([(rings-1)*n+k,(rings-1)*n+k+1,(rings-1)*n+(k+2)%n,len(V)-1])
        return V,F,U
    def spot(s,x,y,a,b,rot=0,n=36,lift=.7):
        t=np.arange(n)/n*2*np.pi; X=a*np.cos(t);Y=b*np.sin(t); r=np.radians(rot); X,Y=X*np.cos(r)-Y*np.sin(r)+x,X*np.sin(r)+Y*np.cos(r)+y; V=np.concatenate([s.disc(X,Y,lift),s.disc(np.array([x]),np.array([y]),lift)]); return V,[[k,k+1,(k+2)%n,n] for k in range(0,n,2)]
def patch(h,pts,lift=.35,rings=4,m=6,side=1):
    p=np.array(pts,float); q=np.vstack([p,p[:1]]); C=CubicSpline(np.arange(len(q)),q,bc_type='periodic')(np.linspace(0,len(p),len(p)*m+1)[:-1]); n=len(C); c=C.mean(0); V=[];F=[]
    for i in range(rings): V.append(c+(C-c)*(1-i/rings))
    V=np.concatenate(V+[c[None]]); x=V[:,0]*side; z=600-V[:,1]; V=np.stack([x,h.skin(x,z)+lift,z],1)
    for i in range(rings-1):
        for k in range(n): F.append([i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k])
    for k in range(0,n,2): F.append([(rings-1)*n+k,(rings-1)*n+k+1,(rings-1)*n+(k+2)%n,len(V)-1])
    return V,F
def mir(V): V=np.array(V).copy(); V[:,0]*=-1; return V
SPARK=[(-13.5,8,6.6,5.0,-12),(13.6,-13.5,3.1,2.4,0)]            # 主高光、次高光：虹膜平面 (图右为正)
def build(only_eye=False):
    h=Head(); E=Eye(h); O={}                                     # 名: (V,F,材质,额外)
    def two(nm,V,F,mat,**k): O[nm+'_L']=(np.array(V),F,mat,k); O[nm+'_R']=(mir(V),[f[::-1] for f in F],mat,k)
    two('眼白',*E.bowl(),'white'); two('眼白影',*E.shade(),'lidshade'); V,F,U=E.iris(); ab=np.array([EYE['a'],EYE['b']]); O['虹膜_L']=(V,F,'iris',dict(uv=U/ab/2+.5)); W=U.copy(); O['虹膜_R']=(mir(V),[f[::-1] for f in F],'iris',dict(uv=U*[-1,1]/ab/2+.5))
    for i,(x,y,a,b,r) in enumerate(SPARK):
        V,F=E.spot(x,y,a,b,r); O['高光%d_L'%i]=(V,F,'spark',{}); V,F=E.spot(-x,y,a,b,-r); O['高光%d_R'%i]=(mir(V),[f[::-1] for f in F],'spark',{})
    for nm in list(O):
        if nm.startswith(('虹膜','高光')):                          # 视线形变：绕眼珠球心转，满值约 8 像素
            V,F,m_,x=O[nm]; sd=1 if nm.endswith('_L') else -1; c=E.c*[sd,1,1]; K={}
            for g,(dx,dz) in dict(g_left=(8,0),g_right=(-8,0),g_up=(0,5),g_down=(0,-5)).items():
                D=V-c; r=np.linalg.norm(D,axis=1,keepdims=True); D2=D+np.array([dx,0,dz]); K[g]=c+D2/np.linalg.norm(D2,axis=1,keepdims=True)*r
            x['keys']=K
    if not only_eye:
        V,F,s=lash(h); two('睫毛',V,F,'lash',attr=dict(lid=np.r_[s[0],np.repeat(s[1:-1],4),s[-1]]))    # lid：对应的眼眶环号（l0..l11 为整数，中间点为半数）
        two('双眼皮',*strip(h,CREASE,.3,.5),'crease'); two('眉',*strip(h,BROW,.6,.9),'brow'); two('嘴线',*strip(h,MOUTH,1.1,.4),'mline')
        for sd,t in ((1,'R'),(-1,'L')): V,F=patch(h,NOSE,side=sd); O['鼻影_'+t]=(V,F if sd>0 else [f[::-1] for f in F],'noseside',{}); 
        O['鼻线']=(*strip(h,NOSELINE,.7,.4),'mline',{})
    print({k:np.round(v,1) for k,v in dict(c=E.c,D=E.D).items()}); 
    for k,(V,F,m,x) in O.items(): assert np.isfinite(V).all(),k
    return h,O
def dump(path,h,O):
    import pickle; ear_in=[]; P,n=h.P,h.n
    mat=[]
    for f in h.F:
        nm=[n[v] for v in f]
        if all(h.inner(x) and 'p' in x for x in nm) and not any('p1' in x for x in nm): mat.append(1)
        elif any(h.inner(x) and x.split(':')[-1][:1] in 'hg' for x in nm) and all(q[1:].isdigit() and int(q[1:]) in range(1,6) for x in nm for q in x.replace('F:','').replace('|','/').split('/')): mat.append(3)      # 上眼皮内壁用睫毛色
        elif all(any(t in x for t in ('ve','ae','ye','yc')) for x in nm) and all(h.isear(x) for x in nm): mat.append(2)
        else: mat.append(0)
    pickle.dump(dict(P=P,F=h.F,names=n,mat=mat,O=O),open(path,'wb'))
if __name__=='__main__':
    h,O=build('eye' in sys.argv); dump(sys.argv[1],h,O); print({k:len(v[1]) for k,v in O.items() if k.endswith('_L')})
