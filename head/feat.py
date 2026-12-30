# 五官：眼白、眼白影、虹膜、高光、睫毛、双眼皮线、眉、嘴线、鼻影。表里都是正面图像素 (u,v)，深度贴脸面
import sys,os; sys.path[:0]=['steps','tools','.']
import numpy as np, cc, copy
from scipy.interpolate import LinearNDInterpolator, CubicSpline, PchipInterpolator
# ---------------- 可调表 ----------------
EYE=dict(R=70.,yaw=20.,pitch=2.,cx=76.,cz=164.,gap=1.8, a=25.2,b=28.8,conc=1.2)     # 眼珠球、虹膜半宽半高
# 各眼形：upper/lower 是眼缘线 (u,v)；in/up/tail 是睫毛外缘；fork 内端小分叉尖相对 up 第一点；dv 双眼皮线下移；d 双眼皮环下移(上,下)；sh 眼白影深浅
OUT_T=[(6.35,338.5,432.6),(6.7,332.8,439),(7.1,326.2,447.5)]
LID={
 '默认':dict(inn=(245.3,430.8),up=[(1,257,418.2),(2,268,412.9),(3,284,410.5),(4,305,410.8),(5,324.5,414.8),(6,346,427)],tail=OUT_T,fork=(-8.5,3.2),dv=3.,sh=.8),
 'e_quarter':dict(upper=[(247.5,430.5),(253,429),(264,428),(282,427.7),(304.6,428),(320.5,429),(330.5,431.5)],lower_up=.3,inn=(244.8,434.2),up=[(1,257,422.6),(2,268,418.6),(3,284,417.2),(4,305,417.4),(5,325,419.8),(6,346.5,429)],tail=[(6.35,338.8,434),(6.7,333,440),(7.1,326.5,448)],fork=(-8.5,3.),dv=5.5,d=(2.,0),sh=.62),
 'e_closed':dict(line=[(247.5,435),(253,441),(264,447.6),(283,452.4),(304,452.8),(320.5,448),(331,439.5)],inn=(243.6,434.6),up=[(1,256.5,436.8),(2,267,442.2),(3,284,445.8),(4,305,446),(5,323,441.2),(6,347,434)],tail=[(6.35,339.5,437.8),(6.7,334,440.4),(7.1,327.5,443.8)],fork=(-9,-1.5),dv=9.,d=(5.,-1.),sh=.05),
 'e_open':dict(upper=[(247.5,426.5),(252.5,416.5),(263.5,411.3),(281.4,409),(304.6,410.3),(321,415.6),(330.5,426.8)],lower_up=-1.2,inn=(244.8,428.6),up=[(1,255.5,410),(2,266.5,402.9),(3,284,399.4),(4,305,400),(5,325,405.6),(6,347,421.5)],tail=OUT_T,fork=(-8,4.),dv=-3.5,d=(-3.,.6),sh=1.),
 'e_smile':dict(line=[(247.5,447),(254,442.4),(266,438),(284,435.4),(303,436.2),(319,440.8),(331,448.2)],inn=(242.6,450),up=[(1,254.5,437.6),(2,266,431.6),(3,284,428.4),(4,304,429.2),(5,322.5,434.4),(6,347,446.8)],tail=[(6.35,340.5,448.3),(6.7,336,449),(7.1,330.5,449.3)],fork=(-8.5,4.),dv=4.,d=(3.,-6.),sh=.05)}
CREASE=[(251,404.4,0),(255,401.4,.8),(262,398.2,1.6),(273,396.3,1.6),(284,396,1.1),(298,397.8,0)]
BROW=[(244.5,362.8,0),(250.5,361.8,1.1),(259,361,2.5),(270,360.7,3.2),(284,361.2,3.1),(299,363,2.6),(315,366.6,1.8),(332,371.8,0)]
MOUTH=[(212.8,537.3,0),(215.5,537,1.4),(220,537.3,1.8),(224.5,538.2,1.6),(229,539.8,0)]
NOSE=[(-1.3,473),(-4,475.8),(-7.3,480.5),(-6.9,484),(-3.8,487),(-1.4,487.4),(-.6,483.5),(-.6,477)]
# 侧面用的鼻影：鼻翼上一小块圆角菱形，离轮廓留一圈肤色；网页里按镜头角度从 NOSE 过渡过来（形变 n_side）
NOSE_SIDE=[(-6.6,475.2),(-9.6,477.2),(-12.6,480.6),(-11.6,485),(-9,488.2),(-6.2,487.4),(-4.9,483.6),(-5.2,478.6)]
NOSELINE=[(207.6,482.5,0),(207.4,485,1.3),(207.4,488,1.4),(207.6,491,0)]
SHADE=[(.15,0),(1,6.5),(2,10),(3,10),(4,10),(5,11),(5.6,10),(6.1,5)]                  # 眼白影：环号、往下的深度
# 耳内两块影形和一条线（耳朵放大图 8x 坐标，从侧面贴上去）
EARSH=[[(560,300),(500,262),(440,262),(375,305),(318,380),(296,470),(308,560),(334,612),(330,520),(345,440),(392,370),(450,330),(505,325)],
 [(560,455),(500,480),(452,535),(446,610),(480,680),(535,722),(600,728),(632,700),(610,655),(588,600),(596,540),(604,490)]]
EARLN=[(470,244,0),(530,266,5),(580,318,9),(604,385,10),(600,450,9),(596,505,8),(618,560,9),(626,610,9),(612,660,8),(634,712,7),(650,742,0)]
e=lambda a,b:'|'.join(sorted((a,b)))
class Head:
    def __init__(s,path='steps/step15.npz'):
        d=np.load(path); s.n=[str(x) for x in d['names']]; s.P=d['P']; s.F=[[int(v) for v in f if v>=0] for f in d['F']]; s.I={x:i for i,x in enumerate(s.n)}
        cen=[i for i in range(len(s.n)) if s.P[i,0]==0]; s.S=cc.Surf(len(s.n),s.F,cen,2)
        inner=lambda x:any(q.split(':')[-1][:1] in 'hgp' and q.split(':')[-1][1:2].isdigit() or q.split(':')[-1].startswith('pc') for q in x.replace('F:','').replace('|','/').split('/'))
        s.inner=inner; ears=('q','k','o','ie','ve','ae','ye','yc'); s.isear=lambda x:any(any(q.startswith(t) and (q[len(t):] or 'x')[0].isdigit() or q in('yca','ycb') for t in ears) for q in x.replace('F:','').replace('|','/').split('/'))
        bad=set(i for i,f in enumerate(s.F) if any(inner(s.n[v]) or s.isear(s.n[v]) for v in f)); nf=len(s.F); s.keep=[k for i in range(2*nf) if i%nf not in bad for k in range(i*16,i*16+16)]; s.set(s.P)
    def set(s,P):
        s.P=P; V=s.V=s.S.pos(P); G=s.S.F[s.keep]; Fn=s.S.fnormal(V)[s.keep]; k=Fn[:,1]>.12*np.linalg.norm(Fn,axis=1); u=np.unique(G[k]); s.sk=LinearNDInterpolator(V[u][:,[0,2]],V[u][:,1])
        ring=lambda c:np.array([V[s.I[q]] for i in range(12) for q in (c+'%d'%i,e(c+'%d'%i,c+'%d'%((i+1)%12)))]); R=ring('l')
        s.lid=CubicSpline(np.arange(25)/2,np.vstack([R,R[:1]]),bc_type='periodic'); s.rim=ring('g')
    def variant(s,P): h=copy.copy(s); h.set(P); return h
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
def strip(h,tab,lift=.5,hgt=.8,m=6,side=1,taper0=True):
    """贴脸面的收尖细条，表 (u,v,宽)"""
    t=np.array(tab,float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(t[:,:2],axis=0).T))]; q=np.linspace(0,d[-1],(len(t)-1)*m+1); C=CubicSpline(d,t[:,:2])(q); W=np.clip(PchipInterpolator(d,t[:,2])(q),0,None)
    D=np.gradient(C,axis=0); D/=np.linalg.norm(D,axis=1,keepdims=True); N=np.stack([-D[:,1],D[:,0]],1); r=[]
    for o,l in ((.5,lift),(0,lift+hgt),(-.5,lift),(0,-1.)):
        x,z=uv(*(C+N*W[:,None]*o).T); r.append(np.stack([x,h.skin(x,z)+l*np.minimum(1,.4+W/2),z],1))
    return tube(*r,tip0=taper0)
def lash(h,st='默认',sub=3):
    T=LID[st]; s0=.42; sU=np.array([s0]+[a for a,_,_ in T['up']]); U=np.array([T['inn']]+[(b,c) for _,b,c in T['up']],float); up=CubicSpline(sU,U)
    sT=np.array([6.]+[a for a,_,_ in T['tail']]); tl=PchipInterpolator(sT,np.array([U[-1]]+[(b,c) for _,b,c in T['tail']],float))
    s=np.r_[s0,np.arange(4,6*2*sub+1)/(2*sub),np.linspace(6,sT[-1],3*sub+1)[1:]]; A=[];M=[];B=[];K=[]
    for q in s:
        k=q<=6.; lo=h.lid(q).copy(); ou=up(q) if k else tl(q); x,z=uv(*ou); sk=float(h.skin(x,z)); fT=lo[1]
        w=np.clip((x-120)/16,0,1); f=(1-w)*(sk+.7)+w*(sk*.32+fT*.68)
        f=fT if not np.isfinite(f) else max(f,sk+.7+1.3*np.clip(q-4.5,0,1)*k)
        b=np.array([float(x),f,float(z)])
        if q==s0 or q==sT[-1]: lo=b.copy()
        r=np.clip((q-6)*2.5,0,1); a=lo+(np.array([-1.3*np.clip(q-5,0,1),1.,-1.7]) if k else np.array([-1.3-.5*r,.8,-1.7*(1-r)]))*min(1,(q-s0)*(2.6 if st=='e_open' else 1.1))*(1 if k else np.clip((sT[-1]-q)*2,0,1))
        m=(a*.5+b*.5); m[1]=max(a[1],b[1])*.6+min(a[1],b[1])*.4+min(2.2,.25*np.hypot(*(a-b)[[0,2]])); bk=(a*.5+b*.5); bk[1]=min(a[1],b[1])-1.2
        A.append(a);M.append(m);B.append(b);K.append(bk)
    V,F=tube(A,M,B,K)
    # 内端上方的小分叉：从睫毛身里伸出来的一小尖
    p1=up(2.1); lo=h.lid(2.1); pl=np.array([lo[0]+207.5,600-lo[2]]); p0=p1*.55+pl*.45; tp=up(1.)+np.array(T['fork']); q1=up(1.45); m1=q1*.72+np.array([h.lid(1.45)[0]+207.5,600-h.lid(1.45)[2]])*.28; W,G=strip(h,[(*p0,2.6),(*m1,3.1),(*(m1*.45+tp*.55+[0,-.35]),1.9),(*tp,0)],1.,1.1,m=4,taper0=False)
    n=len(V); return np.vstack([V,W]),F+[[i+n for i in f] for f in G],np.r_[s[0],np.repeat(s[1:-1],4),s[-1],np.full(len(W),1.5)]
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
    def bowl(s,rings=7,n=36):
        rim=CubicSpline(np.arange(25),np.vstack([s.h.rim,s.h.rim[:1]]),bc_type='periodic')(np.arange(n)/n*24); V=[];F=[]
        for i in range(rings):
            t=1-i/rings
            for p in rim: x,z=s.m[0]+(p[0]-s.m[0])*t,s.m[2]+(p[2]-s.m[2])*t; V.append((x,float(s.white(x,z)) if i else p[1],z))
        V.append((s.m[0],float(s.white(s.m[0],s.m[2])),s.m[2]))
        for i in range(rings-1):
            for k in range(n): F.append([i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k])
        for k in range(0,n,2): F.append([(rings-1)*n+k,(rings-1)*n+k+1,(rings-1)*n+(k+2)%n,len(V)-1])
        return np.array(V),F
    def shade(s,h=None,k=1.,m=49):
        h=h or s.h; t=np.array(SHADE); q=np.linspace(t[0,0],t[-1,0],m); d=PchipInterpolator(t[:,0],t[:,1])(q); d=d*k; L=h.lid(q); V=[];F=[]
        for i in range(m):
            for w in (-4,-2,0,.5,1): x=L[i,0]; z=L[i,2]-(w if w<0 else w*d[i]); V.append((x,z))
        V=np.array(V); f=s.white(V[:,0],V[:,1])+1.35; V=np.stack([V[:,0],f,V[:,1]],1)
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
def plane(E,x,z): o=E.c+E.n*E.D; return o[1]-((x-o[0])*E.n[0]+(z-o[2])*E.n[2])/E.n[1]
def pose(h,E,st):
    """算一个眼形：给眼缘、内壁、双眼皮环、中间一排定目标位置，反推控制点"""
    T=LID[st]; L0=h.V[:len(h.n)]; tgt={}; g=lambda c,k:c+'%d'%(k//2) if k%2==0 else e(c+'%d'%(k//2),c+'%d'%((k//2+1)%12))
    l0=np.array([L0[h.I[g('l',k)]] for k in range(24)]); up,lw=l0[:13],np.vstack([l0[12:],l0[:1]])[::-1]
    fu=lambda x:np.interp(x,up[:,0],up[:,1]); fl=lambda x:np.interp(x,lw[:,0],lw[:,1]); zu=lambda x:np.interp(x,up[:,0],up[:,2]); zl=lambda x:np.interp(x,lw[:,0],lw[:,2])
    near=lambda x,z:np.clip(1.6-1.0*np.hypot((x-(E.c+E.n*E.D)[0])/E.E['a'],(z-(E.c+E.n*E.D)[2])/E.E['b']),0,1)
    def lay(x,z,b=0):
        w=np.clip((zu(x)-z)/max(zu(x)-zl(x),1e-3),0,1); f=fu(x)*(1-w)+fl(x)*w+3.*4*w*(1-w)+b; p=plane(E,x,z)+2.8+b; k=near(x,z); return max(f,p) if k>=1 else f*(1-k)+max(f,p)*k
    du,dl=T.get('d',(0,0)); new=l0.copy(); C=None
    if 'line' in T: q=np.array(T['line'],float); C=CubicSpline(*uv(q[:,0],q[:,1])); xr=uv(q[[0,-1],0],[0,0])[0]
    else: q=np.array(T['upper'],float); Cu=CubicSpline(np.arange(7)*2,np.stack(uv(q[:,0],q[:,1]),1))
    for k in range(24):
        x,f,z=l0[k]; top=k<=12
        if C is not None: x=np.clip(x,*xr); z1=float(C(x))+(-.35 if top else .45); f1=lay(x,z1,.3 if top else -.5)
        elif top: x,z1=Cu(k); f1=lay(x,z1) if z1<z else f+(z1-z)*.25
        else: z1=z+T['lower_up']*np.sin(np.pi*(k-12)/12); f1=f
        new[k]=(x,f1,z1)
    for k in range(24):
        D=new[k]-l0[k]; tgt[g('l',k)]=new[k]; off=L0[h.I[g('h',k)]]-l0[k]; tgt[g('h',k)]=new[k]+off; off=L0[h.I[g('g',k)]]-l0[k]; tgt[g('g',k)]=new[k]+off
        s_=k/2; wd=np.sin(np.pi*min(1,s_/6)) if k<=12 else np.sin(np.pi*(s_-6)/6); dz=np.array([0,0,-(du if k<=12 else dl)*wd]); nd=g('d',k); tgt[nd]=L0[h.I[nd]]+dz
        if k%2==0: md=e('d%d'%(k//2),'l%d'%(k//2))
        else: i,j=k//2,(k//2+1)%12; md='F:'+'/'.join(sorted(('d%d'%i,'d%d'%j,'l%d'%i,'l%d'%j)))
        m0=L0[h.I[md]]; m1=m0+.5*(D+dz); st_=abs(D[2])/36; m1[1]=max(m1[1]+3.2*st_*(k<=12),plane(E,m1[0],m1[2])+3.4 if near(m1[0],m1[2])>.55 else -1e9); tgt[md]=m1
    ix=np.array([h.I[x] for x in tgt]); Y=np.array(list(tgt.values())); Q=h.P.copy()
    for _ in range(8): Q[ix]+=.85*(Y-h.S.pos(Q)[ix])
    return h.variant(Q)
def eye_parts(h,E,st):
    """跟着眼皮动的件"""
    V,F,s=lash(h,st); o={'睫毛':(V,F,'lash',dict(attr=dict(lid=s)))}; dv=LID[st]['dv']; o['双眼皮']=(*strip(h,[(u,v+dv,w) for u,v,w in CREASE],.4,.5),'crease',{}); V,F=E.shade(h,LID[st]['sh']); 
    if st=='e_open':                                            # 睁大时眼白上沿也抬了，影子往前提一点，但不许越过虹膜
        O_=E.c+E.n*E.D; r=np.hypot((V[:,0]-O_[0])/E.E['a'],(V[:,2]-O_[2])/E.E['b']); V=V.copy(); V[:,1]=np.where(r<1.12,np.minimum(V[:,1]+1.8,plane(E,V[:,0],V[:,2])-E.E['conc']-.8),V[:,1]+1.8)
    o['眼白影']=(V,F,'lidshade',{}); return o
class EarSide:
    """耳朵外侧面的高度场 x(f,z)"""
    def __init__(s,h):
        ks=[i for i,x in enumerate(h.n) if h.isear(x) and not any(q[0] in 'qkr' and q[-1].isdigit() for q in x.replace('F:','').replace('|','/').split('/'))]; fi=[i for i,f in enumerate(h.F) if all(v in set(ks) for v in f)]
        G=h.S.F[[k for i in fi for k in range(i*16,i*16+16)]]; Fn=h.S.fnormal(h.V)[[k for i in fi for k in range(i*16,i*16+16)]]; k=Fn[:,0]>.05*np.linalg.norm(Fn,axis=1); u=np.unique(G[k]); s.x=LinearNDInterpolator(h.V[u][:,[1,2]],h.V[u][:,0])
    def at(s,p,lift): f,z=p[:,0]/8-45,210-p[:,1]/8; return np.stack([s.x(f,z)+lift,f,z],1)
def ear_marks(h):
    S=EarSide(h); O={}
    for j,pts in enumerate(EARSH):
        p=np.array(pts,float); q=np.vstack([p,p[:1]]); C=CubicSpline(np.arange(len(q)),q,bc_type='periodic')(np.linspace(0,len(p),len(p)*4+1)[:-1]); n=len(C)
        if j==0: spine=np.array([[(C[k]+C[-k])/2] for k in range(n)]).reshape(-1,2)        # 弯条：往对边收，不往中心收
        else: spine=np.repeat(C.mean(0)[None],n,0)
        R=6; V=np.vstack([C+(spine-C)*(r/R) for r in range(R+1)]); F=[[r*n+k,r*n+(k+1)%n,(r+1)*n+(k+1)%n,(r+1)*n+k] for r in range(R) for k in range(n)]; O['耳影%d'%j]=(S.at(V,1.0),[f[::-1] for f in F],'ear',dict(attr=dict(_SB=np.full(len(V),3.))))
    t=np.array(EARLN,float); C=CubicSpline(np.arange(len(t)),t[:,:2])(np.linspace(0,len(t)-1,61)); W=np.clip(PchipInterpolator(np.arange(len(t)),t[:,2])(np.linspace(0,len(t)-1,61)),0,None); D=np.gradient(C,axis=0); D/=np.linalg.norm(D,axis=1,keepdims=True); N=np.stack([-D[:,1],D[:,0]],1)
    O['耳线']=(np.vstack([S.at(C+N*W[:,None]*w,1.45) for w in(-.5,0,.5)]),[[61*r+k,61*r+k+1,61*(r+1)+k+1,61*(r+1)+k] for r in(0,1) for k in range(60)],'mline',{}); return O
def cover(h,hc,E,n=36,R=7):
    """远眼遮片：侧到 50 度以后渐显，把远侧眼盖成皮肤。h 默认，hc 闭眼"""
    c=np.array([79.,161.]); r=[h.V[h.I[q]][[0,2]] for i in range(12) for q in('e%d'%i,)]; b=CubicSpline(np.arange(13),np.vstack([r,r[:1]]),bc_type='periodic')(np.arange(n)/n*12); b=c+(b-c)*1.05; V=[];F=[]
    for i in range(R):
        t=1-i/R
        for p in b: x,z=c+(p-c)*t; V.append((x,max(float(hc.skin(x,z)),float(h.skin(x,z)))-.8*(t>.99)+.9*(1-t**4),z))
    V.append((c[0],float(hc.skin(*c))+.9,c[1])); F=[[i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k] for i in range(R-1) for k in range(n)]+[[(R-1)*n+k,(R-1)*n+k+1,(R-1)*n+(k+2)%n,len(V)-1] for k in range(0,n,2)]
    return np.array(V),F
SPARK=[(-13.5,6.2,6.4,4.9,-12),(13.6,-13.5,3.1,2.4,0)]            # 主高光、次高光：虹膜平面 (图右为正)
STATES=['e_quarter','e_closed','e_open','e_smile']
def build(only_eye=False):
    h=Head(); E=Eye(h); O={}; flip=lambda F:[f[::-1] for f in F]
    def two(nm,V,F,mat,**k):
        kr=dict(k); 
        if 'keys' in k: kr['keys']={a:mir(b) for a,b in k['keys'].items()}
        O[nm+'_L']=(np.array(V),F,mat,k); O[nm+'_R']=(mir(V),flip(F),mat,kr)
    H={st:pose(h,E,st) for st in STATES}; h.keys={st:H[st].P for st in STATES}; h.H=H; h.E=E
    V,F=E.bowl(); W=V.copy(); n=36; d=CubicSpline(np.arange(25),np.vstack([H['e_open'].rim-h.rim,(H['e_open'].rim-h.rim)[:1]]),bc_type='periodic')(np.arange(n)/n*24)
    for i in range(3): W[i*n:(i+1)*n]+=d*(1,.45,.1)[i]
    two('眼白',V,F,'white',keys={'e_open':W})
    V,F,U=E.iris(); ab=np.array([EYE['a'],EYE['b']]); O['虹膜_L']=(V,F,'iris',dict(uv=U/ab/2+.5)); O['虹膜_R']=(mir(V),flip(F),'iris',dict(uv=U*[-1,1]/ab/2+.5))
    for i,(x,y,a,b,r) in enumerate(SPARK):
        V,F=E.spot(x,y,a,b,r); O['高光%d_L'%i]=(V,F,'spark',{}); V,F=E.spot(-x,y,a,b,-r); O['高光%d_R'%i]=(mir(V),flip(F),'spark',{})
    for nm in list(O):
        if nm.startswith(('虹膜','高光')):                          # 视线形变：绕眼珠球心转，满值约 8 像素
            V,F,m_,x=O[nm]; c=E.c*[1 if nm.endswith('_L') else -1,1,1]; K={}
            for g,(dx,dz) in dict(g_left=(8,0),g_right=(-8,0),g_up=(0,5),g_down=(0,-5)).items():
                D=V-c; r=np.linalg.norm(D,axis=1,keepdims=True); D2=D+np.array([dx,0,dz]); K[g]=c+D2/np.linalg.norm(D2,axis=1,keepdims=True)*r
            x['keys']=K
    base=eye_parts(h,E,'默认'); var={st:eye_parts(H[st],E,st) for st in STATES}
    for nm,(V,F,m,x) in base.items():
        if only_eye and nm!='眼白影': continue
        for st in STATES: assert len(var[st][nm][0])==len(V)
        two(nm,V,F,m,keys={st:var[st][nm][0] for st in STATES},**x)
    if not only_eye:
        two('眉',*strip(h,BROW,.6,.9),'brow'); two('嘴线',*strip(h,MOUTH,1.1,.4),'mline')
        for sd,t in ((1,'R'),(-1,'L')): V,F=patch(h,NOSE,side=sd); O['鼻影_'+t]=(V,F if sd>0 else flip(F),'noseside',dict(keys={'n_side':patch(h,NOSE_SIDE,lift=.5,side=sd)[0]}))
        O['鼻线']=(*strip(h,NOSELINE,.7,.4),'mline',{})
        for nm,(V,F,m,x) in ear_marks(h).items(): two(nm,V,F,m,**x)
        V,F=cover(h,H['e_closed'],E); two('远眼遮片',V,F,'film',edge=np.r_[np.repeat(np.minimum(1,np.arange(7)/2.5),36),1.])
    for k,(V,F,m,x) in O.items(): assert np.isfinite(V).all(),(k,int((~np.isfinite(V)).any(1).sum()))
    return h,O
def check(h,O):
    """形变过程里：虹膜和高光有没有穿出皮肤、睫毛有没有陷进皮肤（像素，负数为穿）"""
    from matplotlib.path import Path
    E=h.E; I=np.vstack([O[k][0] for k in ('虹膜_L','高光0_L','高光1_L')]); lp=lambda P:P[(P[:,0]>30)]
    for st in STATES:
        r=[]
        for t in (.25,.5,.75,1.):
            q=h.variant(h.P*(1-t)+h.keys[st]*t); L=q.lid(np.linspace(0,12,121)); ins=Path(L[:,[0,2]]).contains_points(I[:,[0,2]],radius=.0); o=~ins; a=(q.skin(I[o,0],I[o,2])-I[o,1]); V,F,m,x=O['睫毛_L']; W=V*(1-t)+x['keys'][st]*t; n=(len(V)-2)//4*4+0; b=(W[:,1]-q.skin(W[:,0],W[:,2]))[2:166:4]
            r.append('%.1f/%.1f'%(np.nanmin(a) if len(a) else 99,np.nanmin(b)))
        print(st,'虹膜余量/睫毛余量 @25,50,75,100%:',' '.join(r))
def dump(path,h,O):
    import pickle; P,n=h.P,h.n; mat=[]
    for f in h.F:
        nm=[n[v] for v in f]; js=[q for x in nm for q in x.replace('F:','').replace('|','/').split('/')]
        if all(h.inner(x) and 'p' in x for x in nm) and not any('p1' in x for x in nm): mat.append(1)
        elif any(q[0] in 'hg' and q[1:].isdigit() for q in js) and all(q[1:].isdigit() and int(q[1:]) in range(1,7) for q in js): mat.append(3)      # 上眼皮内壁用睫毛色
        else: mat.append(0)
    pickle.dump(dict(P=P,F=h.F,names=n,mat=mat,O=O,keys=h.keys),open(path,'wb'))
if __name__=='__main__':
    h,O=build('eye' in sys.argv); dump(sys.argv[1],h,O); check(h,O) if len(sys.argv)<3 else 0; print({k:len(v[1]) for k,v in O.items() if k.endswith('_L')})
