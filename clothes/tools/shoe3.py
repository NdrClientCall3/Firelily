# 一字带小皮鞋 + 短白袜，按新脚做（脚自己的坐标，左脚，鞋尖 -Y）。硬面放样：底、跟、鞋面、滚边、带子、扣、画线。
# 鞋口从脚背中段起，一圈都贴着袜子；横带照脚背剖面走，不拱；鞋头圆、前低后高有坡度。
import numpy as np
from pattern import resample
from collar import crv
from fit import hull2
from shoe2 import loft,cap,sm
G=dict(side=.0036,toe=.0075,heel=.0060,sole=.0058,welt=.0021,heelh=.0120,spring=.0040,box=.0165,   # box：鞋头前端先起来的高度（底以上）
 throat=.375,zback=.0465,zmid=.0400,sock=.0020,rim=.0012,strap=-.0500,sw=.0095,st=.0017,n=48,k=9)
T_=np.array([0,.015,.05,.10,.18,.28,.40,.54,.68,.80,.90,.96,1]); WO=np.array([0,.46,.73,.89,.985,1.0,.95,.83,.76,.755,.67,.47,0]); WI=np.array([0,.48,.76,.91,.97,.955,.86,.73,.70,.735,.67,.47,0])      # 外侧、内侧半宽，沿鞋长
def outline(foot,grow=0.):
    q=foot[foot[:,2]<.036]; y0,y1=q[:,1].min(),q[:,1].max(); w=lambda t:(lambda p:(p[:,0].min(),p[:,0].max()))(q[np.abs(q[:,1]-(y0+(y1-y0)*t))<.008]); b,h=w(.30),w(.86); W=(b[1]-b[0])/2+G['side']; xb,xh=sum(b)/2,sum(h)/2; y0-=G['toe']; y1+=G['heel']
    t=.5-.5*np.cos(np.pi*np.linspace(0,1,400)); so,si=np.interp(t,T_,WO),np.interp(t,T_,WI)
    for _ in range(22): so[1:-1]=.25*so[:-2]+.5*so[1:-1]+.25*so[2:]; si[1:-1]=.25*si[:-2]+.5*si[1:-1]+.25*si[2:]
    cx=xb-.0025*(1-sm(t/.25))+(xh-xb)*sm((t-.30)/.55); y=y0+(y1-y0)*t; C=np.r_[np.stack([cx+so*W,y],1),np.stack([cx-si*W,y],1)[::-1][1:-1]]; C=resample(np.r_[C,C[:1]],G['n'])[:-1]
    g=np.roll(C,-1,0)-np.roll(C,1,0); g/=np.linalg.norm(g,axis=1)[:,None]; C=C+np.stack([g[:,1],-g[:,0]],1)*grow; return C,(C[:,1]-y0)/(y1-y0)
def build(P,ray):
    foot=P[P[:,2]<.101]; O,t=outline(foot); n=len(O); L0,L1=O[:,1].min(),O[:,1].max(); L=L1-L0; o3=lambda q,z:np.c_[q,np.broadcast_to(z,(len(q),))]; gr=lambda g:outline(foot,g)[0]; out={}; W=G['welt']
    # 底和跟
    sp=G['spring']*np.clip((.22-t)/.22,0,1)**1.7; hs=G['heelh']-G['sole']; zb=sp+hs*sm((t-.44)/.24); zt=zb+G['sole']
    V,F=loft([o3(gr(W*.3),zb),o3(gr(W),zb+.0009),o3(gr(W),zt-.0008),o3(gr(W*.65),zt),o3(O,zt)]); out['鞋底']=(V,np.r_[F,cap(np.arange(n),True)],'shoe',1)
    k=t>.700; q=gr(W*.55); q=np.roll(q,-np.where(k)[0][0],0)[:k.sum()] ; e0,e1=q[0].copy(),q[-1].copy(); q[0,1]=q[-1,1]=(e0[1]+e1[1])/2; q=crv(q,22,2); line=np.stack([q[-1]+(q[0]-q[-1])*s_ for s_ in np.linspace(0,1,8)[1:-1]]); lp=np.r_[q,line]
    V,F=loft([o3(lp+(lp.mean(0)-lp)*.03,0.),o3(lp,.0011),o3(lp,hs+.0008)]); out['鞋跟']=(V,np.r_[F,cap(np.arange(len(lp)),True)],'shoe',0)
    # 鞋口：每个方向在脚面上找到袜子外面那一点。前沿搭在脚背上，两侧下到踝骨下面，后跟升到跟腱
    a=np.arange(n)/n*2*np.pi; c,s=np.cos(a),np.sin(a); th=G['throat']; yt=L0+L*th; ax=foot[(foot[:,2]>.085)]; cx,cy=(ax[:,0].min()+ax[:,0].max())/2,(ax[:,1].min()+ax[:,1].max())/2; M=np.empty((n,3)); off=G['sock']+G['rim']; yb=foot[np.abs(foot[:,2]-G['zback'])<.004][:,1].max()
    front=lambda y,x:(lambda h:h[2] if h is not None else .03)(ray(np.array((x,y,.13)),np.array((0,0,-1.))))
    vv=.5-.5*np.sign(c)*np.abs(c)**.90; zt0=front(yt,cx+.002); ym=yt+(yb-yt)*.5; sg=np.where(s>=0,1.,-1.); zv=np.interp(vv,[0,.03,.10,.20,.34,.50,.72,.90,1],[zt0,zt0-.0005,zt0-.0035,.0430,.0410,G['zmid'],.0412,.0440,G['zback']])
    def spot(i,y,z):
        """这个高度、这个方向上，袜子外面那一点"""
        if vv[i]<.5: o,dd=np.array((cx,y,z)),np.array((sg[i],0,0.))
        else: ph=(vv[i]-.5)/.5*np.pi/2; o,dd=np.array((cx,min(ym,yb-.028),z)),np.array((sg[i]*np.cos(ph),np.sin(ph),0))
        h=ray(o+dd*.10,-dd); return (h if h is not None else o+dd*.026)+dd*off
    for i in range(n): y=yt+(yb-yt)*vv[i]; M[i]=(cx+.002,yt,zt0+off) if vv[i]<.004 else spot(i,y,zv[i])
    M[:,2]+=np.interp(vv,[0,.15],[off,0])*(vv>=.004)
    for it in range(3):
        M=.5*M+.25*(np.roll(M,1,0)+np.roll(M,-1,0))
        for i in range(n):
            if vv[i]>=.06: p=spot(i,M[i,1],M[i,2]); M[i]=(p[0],p[1] if vv[i]>=.5 else M[i,1],M[i,2])
            else: M[i,2]=max(M[i,2],front(M[i,1],M[i,0])+off)
    for i in range(n):                                          # 鞋口前沿是圆的，不出方角
        if vv[i]<.34:
            w_=.0315*np.sqrt(max(0,1-(1-vv[i]/.34)**2)); x=M[i,0]-(cx+.002)
            if abs(x)>w_: M[i,0]=cx+.002+np.sign(x)*w_; M[i,2]=max(front(M[i,1],M[i,0])+off,.0405)
    for _ in range(3): k_=vv<.40; Ms=.5*M+.25*(np.roll(M,1,0)+np.roll(M,-1,0)); M[k_]=Ms[k_]
    for i in range(n):
        if vv[i]<.34: M[i,2]=max(M[i,2],front(M[i,1],M[i,0])+off)
    # 鞋面：脚藏在里面，不照脚趾起伏。顶面是一片前低后高的顺坡，横着微拱；靠边一圈用圆角翻下来接到沿条
    K=G['k']; U=[]; fr=sm((.50-t)/.24); cen=np.interp(O[:,1],[L0,L0+.06,yt],[O[:,0].mean()-.001,O[:,0].mean()-.001,cx+.002]); g=O-np.stack([np.interp(t,[0,1],[O[:,0].mean(),cx]),np.clip(O[:,1],L0+.045,L1-.032)],1); g/=np.linalg.norm(g,axis=1)[:,None]; zr=M[vv<.02][:,2].mean(); W0=(O[:,0].max()-O[:,0].min())/2
    ridge=lambda y:np.interp(y,np.linspace(L0,yt,9),crv(np.array([(0,.0262),(.25,.0322),(.55,.0385),(.82,.0450),(1,zr)]),8,3)[:,1])
    for j in range(K+1):
        s_=j/K; hz=s_**np.interp(fr,[0,1],[1.30,1.55]); q=O*(1-hz)[:,None]+M[:,:2]*hz[:,None]; dist=np.linalg.norm(q-O,axis=1); H=M[:,2]-zt
        dx=(q[:,0]-np.interp(q[:,1],[L0,yt],[O[:,0].mean()-.001,cx+.002]))/W0; T=ridge(q[:,1])-.0105*dx**2; T=T*(1-hz**5)+M[:,2]*hz**5; rad=np.clip(dist/.0200,0,1); z_f=(T-zt)*(1-(1-rad)**2.1)**(1/1.75)
        z_s=H*(1-(1-s_)**1.45); z=zt+z_f*fr+z_s*(1-fr); bul=.0026*np.sin(np.pi*min(1,s_*1.2))*(1-fr*.70); U.append(np.c_[q+g*bul[:,None],z])
    U=np.array(U)
    for _ in range(5): Z=U[1:-1]; U[1:-1]=.6*Z+.13*(np.roll(Z,1,1)+np.roll(Z,-1,1))+.07*(U[:-2]+U[2:])
    M_=U[-1]; 
    for _ in range(4): M_[:,2]=.5*M_[:,2]+.25*(np.roll(M_[:,2],1)+np.roll(M_[:,2],-1))      # 口沿的高低抹成一条顺弧
    e=U[-1]; din=np.stack([np.full(n,cx),np.clip(e[:,1],yt+.022,yb-.020)],1)-e[:,:2]; din/=np.linalg.norm(din,axis=1)[:,None]+1e-9; I3=lambda a_,b_:np.c_[e[:,:2]+din*a_,e[:,2]+b_]
    V,F=loft(list(U)+[I3(.0008,.0007),I3(.0024,.0005),I3(.0040,-.0012),I3(.0046,-.0060)]); out['鞋面']=(V,F,'shoe',1)
    x_=np.linspace(0,2*np.pi,6)[:-1]; R=[np.c_[e[:,:2]+din*(.0002+.0010*np.cos(b_)),e[:,2]+.0002+.0010*np.sin(b_)] for b_ in x_]; out['滚边']=(*loft(R+[R[0]],flip=True),'shoe',1)
    # 横带：在脚的横剖面上贴着走，两头压在鞋帮外面，外侧那头长一点穿过扣
    from mathutils import Vector; from mathutils.bvhtree import BVHTree
    nu=U.shape[1]; Iu=np.arange(U.shape[0]*nu).reshape(-1,nu); Ju=np.roll(Iu,-1,1); TU=BVHTree.FromPolygons([tuple(p) for p in U.reshape(-1,3)],[tuple(map(int,x)) for x in np.stack([Iu[:-1],Ju[:-1],Ju[1:],Iu[1:]],-1).reshape(-1,4)])
    ys=G['strap']; xc,zc=cx+.002,.026; hw0=G['sw']/2; an=np.linspace(-1.75,1.75,181); D_=np.stack([np.sin(an),0*an,np.cos(an)],1)
    def path(y):
        """这个前后位置上，绷在脚背和鞋帮外面的一条线"""
        o_=np.array((xc,y,zc)); rf=[];ru=[]
        for d in D_:
            h=ray(o_+d*.10,-d); rf.append(((h-o_)@d if h is not None else .03)+G['sock']+.0007); h=TU.ray_cast(Vector(o_+d*.10),Vector(-d)); ru.append((np.array(h[0])-o_)@d+.0009 if h[0] is not None else 0)
        rf,ru=np.array(rf),np.array(ru); rr=np.maximum(rf,ru); lo=rr.copy()
        for _ in range(30): rr[1:-1]=.25*rr[:-2]+.5*rr[1:-1]+.25*rr[2:]; rr=np.maximum(rr,lo)
        return o_+D_*rr[:,None],ru>0
    Cf,_=path(ys-hw0); Cm,on=path(ys); Cb,_=path(ys+hw0)
    ia=np.where(on&(an<0))[0].max(); ib=np.where(on&(an>0))[0].min(); zo=Cm[ib,2]; sl=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Cm,axis=0),axis=1))]; k0=int(np.searchsorted(sl,sl[ia]-.0040)); k1=int(np.searchsorted(sl,sl[ib]+.0100)); r=31; u_=np.linspace(sl[k0],sl[k1],r); I_=lambda C_:np.stack([np.interp(u_,sl,C_[:,k_]) for k_ in range(3)],1)
    qm,qf,qb=I_(Cm),I_(Cf),I_(Cb)
    for _ in range(3):
        for q_ in(qm,qf,qb): q_[1:-1]=.25*q_[:-2]+.5*q_[1:-1]+.25*q_[2:]
    wv=qb-qf; wv/=np.linalg.norm(wv,axis=1)[:,None]; tg=np.gradient(qm,axis=0); tg/=np.linalg.norm(tg,axis=1)[:,None]; nr=np.cross(tg,wv); nr*=np.sign(nr[r//2,2]); nr/=np.linalg.norm(nr,axis=1)[:,None]; mid=np.maximum(((qm-.5*(qf+qb))*nr).sum(1),0)[:,None]*nr+.5*(qf+qb)      # 带面跟着脚背的坡一起斜
    s1=np.linspace(0,1,r); hw=(hw0*np.where(s1>.95,np.sqrt(np.clip(1-((s1-.95)/.05)**2,.06,1)),1))[:,None]; st=G['st']
    pr=[(-1,-.1),(-1,.6),(-.84,1),(.84,1),(1,.6),(1,-.1)]; V,F=loft([mid+nr*b_*st+wv*hw*a_ for a_,b_ in pr],False,True); E=lambda w_:[[r*k_+w_ for k_ in(0,1,4,5)],[r*k_+w_ for k_ in(1,2,3,4)]]; out['带子']=(V,np.r_[F,E(0),np.array(E(r-1))[:,::-1]],'shoe',0)
    # 画线：细长的扁条，立在边沿上
    def ribbon(C_,N_,w_,closed): return loft([C_-N_*w_,C_+N_*w_],closed)
    Nz=np.zeros((n,3)); Nz[:,:2]=-din*.75; Nz[:,2]=.66; out['线_鞋口']=(*ribbon(np.c_[e[:,:2]-din*.00005,e[:,2]+.00135],Nz,.00055,True),'mline',0)
    for q_,nm in((-1,'前'),(1,'后')): c_=(mid+nr*(st+.0002)+wv*hw*q_*.97)[1:-1]; out['线_带'+nm]=(*ribbon(c_,wv[1:-1],.00050,False),'mline',0)
    i=int(np.argmin(np.abs(mid[:,2]-(zo+.0035))+(mid[:,0]<cx)*9)); pc=mid[i]+nr[i]*(st+.0003); ex,ey,en=tg[i],wv[i],nr[i]; a=np.linspace(0,2*np.pi,13)[:-1]
    fm=lambda r_,h:pc+(np.sign(np.cos(a))*np.abs(np.cos(a))**.4*r_*.80)[:,None]*ex+(np.sign(np.sin(a))*np.abs(np.sin(a))**.4*r_*1.18)[:,None]*ey+en*h; out['扣']=(*loft([fm(.0056,0),fm(.0056,.0010),fm(.0041,.0010),fm(.0041,0)],flip=True),'buckle',0)
    out['扣针']=(*loft(np.array([[pc-ex*.0044+ey*u_*.0005+en*h_,pc+ex*.0044+ey*u_*.0005+en*h_] for u_,h_ in((-1,0),(-1,.0011),(1,.0011),(1,0))]),False,True),'buckle',0)
    return out,dict(M=M,U=U,cx=cx,cy=cy,L=L,strap=ys)
def sock(P,m,ray,z1=.150,n=28):
    """短白袜：贴着脚踝，前面脚踝弯处两道、后面跟腱上一道松褶；袜口一道宽边"""
    cx,cy=m['cx'],m['cy']; a=np.arange(n)/n*2*np.pi; zz=np.r_[np.linspace(.020,.060,9),np.linspace(.0635,z1-.017,20)]; R=[]; D=[]
    for z in zz:
        k=np.clip((.086-z)/.060,0,1); r=[]; dd=[]
        for b in a:
            d=np.array((np.sin(b),-np.cos(b),.62*k*max(0,np.cos(b)))); d/=np.linalg.norm(d); c=np.array((cx+.003*k,cy-.058*k**1.2*max(0,np.cos(b))**.6,z)); h=ray(c+d*.11,-d); p_=h if h is not None else c+d*.028; r.append(p_+d*(G['sock']*sm((p_[2]-.030)/.007)-.0030*(1-sm((p_[2]-.030)/.007)))); dd.append(d)      # 鞋口以下收进去，不顶鞋面
        R.append(r); D.append(dd)
    R,D=np.array(R),np.array(D); R0=R.copy()
    for _ in range(3): R[1:-1]=.25*R[:-2]+.5*R[1:-1]+.25*R[2:]; R=.5*R+.25*(np.roll(R,1,1)+np.roll(R,-1,1)); R+=D*np.maximum(((R0-R)*D).sum(-1),0)[...,None]*.95
    # 褶：几道弯月形的软棱，两头消失；前面三道、后面两道，左右错开
    w=np.zeros(R.shape[:2]); an=(a+np.pi)%(2*np.pi)-np.pi
    for z0,a0,wa,am,tl in((.0840,.10,1.25,.0024,.006),(.0975,-.30,1.05,.0017,-.005),(.0800,3.00,.95,.0018,.004)):
        da=(an-a0+np.pi)%(2*np.pi)-np.pi; u=(zz[:,None]-(z0+tl*np.sin(da)-.006*(1-np.cos(da))))/.0046; w+=am*np.exp(-u*u)*np.clip(1-np.abs(da/wa),0,1)[None]**.7
    R=R+D*w[...,None]; o2=lambda r,g:r+np.c_[(r[:,:2]-r[:,:2].mean(0))/np.linalg.norm(r[:,:2]-r[:,:2].mean(0),axis=1)[:,None],np.zeros(n)]*g
    def ring(z): c=np.array((cx,cy,z)); r=np.array([(lambda h,d:(h if h is not None else c+d*.028)+d*G['sock'])(ray(c+np.array((np.sin(b),-np.cos(b),0))*.09,-np.array((np.sin(b),-np.cos(b),0))),np.array((np.sin(b),-np.cos(b),0))) for b in a]); return .5*r+.25*(np.roll(r,1,0)+np.roll(r,-1,0))
    e0,e1=ring(z1-.0155),ring(z1); B=[o2(e0,.0003)-(0,0,.0004),o2(e0,.0014)-(0,0,.0002),o2(e0,.0017)+(0,0,.0014),o2(e1,.0016)-(0,0,.0014),o2(e1,.0009),o2(e1,-.0008)+(0,0,.0001),o2(e1,-.0014)-(0,0,.0070)]; return loft(list(R)+B)
