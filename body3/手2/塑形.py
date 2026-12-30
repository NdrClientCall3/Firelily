# 按骨架包肉：每个指、掌骨、肉垫都是沿骨头扫出来的软体，柔和并在一起。只算"到皮肤的距离"，网格另建
import numpy as np, sys
from scipy.interpolate import PchipInterpolator as Pc
from scipy.spatial import cKDTree
import 解剖 as A
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b+(a-b)*h-k*h*(1-h)
def smax(a,b,k): return -smin(-a,-b,k)
class Sweep:
    """中心线 C（n×3）+ 局部架 F（n×3×3：t,l,d）+ 半宽 hw、背厚 hd、掌厚 hp（对弧长 s 的曲线）；ex 截面方圆"""
    def __init__(s,C,F,S,hw,hd,hp,ex=2.2,cap=(None,None)):
        s.C,s.F,s.S=C,F,S; s.hw,s.hd,s.hp,s.ex,s.cap=hw,hd,hp,ex,cap; s.T=cKDTree(C); s.L=S[-1]
    def loc(s,P):
        _,j=s.T.query(P); v=P-s.C[j]; q=np.einsum('ij,ijk->ik',v,s.F[j]); return s.S[j],q
    def __call__(s,P):
        sj,q=s.loc(P); t,a,b=q.T; ss=np.clip(sj+t,0,s.L); w,hd,hp=s.hw(ss),s.hd(ss),s.hp(ss)
        o=np.where(sj>=s.L-1e-6,np.maximum(t,0),0); i=np.where(sj<=1e-6,np.minimum(t,0),0)
        c1=s.cap[1] or w; c0=s.cap[0] or w
        h=np.where(b>0,hd,hp); e=np.where(b>0,s.ex[0],s.ex[1]) if isinstance(s.ex,tuple) else s.ex
        e=2+(e-2)*np.where(o>0,np.maximum(0,1-o/c1*1.5),1); cr=(np.abs(a/w)**e+np.abs(b/h)**e)**(1/e); n=np.sqrt(cr**2+(o/c1)**2+(i/c0)**2)+1e-9
        r=np.sqrt(a*a+b*b+o*o+i*i); r0=np.minimum(w,h)
        return np.where(r>1e-6,np.where(n>1,(n-1)*r/n,np.maximum((n-1)*r/n,(n-1)*r0)),-r0)
    def pt(s,x,th):
        """弧长 x、角度 th（0=拇指侧向 +l？ 见用处）处的皮肤点"""
        i=np.searchsorted(s.S,np.clip(x,0,s.L)); i=min(i,len(s.S)-1); F=s.F[i]; c=s.C[i]+F[:,0]*(np.clip(x,0,s.L)-s.S[i])
        u,v=np.cos(th),np.sin(th); w=s.hw(x); h=s.hd(x) if v>0 else s.hp(x); e=s.ex[0 if v>0 else 1] if isinstance(s.ex,tuple) else s.ex
        r=(abs(u/w)**e+abs(v/h)**e)**(-1/e); return c+F[:,1]*u*r+F[:,2]*v*r
def line(J,Fr,bl=5.0,ds=.4,ext=0.):
    bl=np.broadcast_to(np.array(bl,float),(len(J),))
    """关节折线 → 圆顺中心线：弯曲摊在关节前后 bl 毫米里"""
    from scipy.spatial.transform import Rotation as Ro, Slerp
    L=np.linalg.norm(np.diff(J,axis=0),axis=1); L=L.copy(); cum=np.r_[0,np.cumsum(L)]; S=np.arange(0,cum[-1]+ds/2,ds); R=[Ro.from_matrix(f) for f in Fr]; F=np.empty((len(S),3,3))
    for i,s in enumerate(S):
        k=min(np.searchsorted(cum,s,'right')-1,len(L)-1); f=Fr[k]
        for j in range(1,len(L)):
            t=(s-cum[j]+bl[j])/(2*bl[j])
            if 0<t<1: t=t*t*(3-2*t); f=Slerp([0,1],Ro.concatenate([R[j-1],R[j]]))([t]).as_matrix()[0]
        F[i]=f
    d=F[:,:,0]*ds; C=J[0]+np.r_[np.zeros((1,3)),np.cumsum((d[1:]+d[:-1])/2,0)]
    # 把走样拉回关节位置
    off=np.array([J[k]-C[min(np.searchsorted(S,c),len(S)-1)] for k,c in enumerate(cum)]); C=C+np.stack([np.interp(S,cum,off[:,i]) for i in range(3)],1)
    return C,F,S,cum
def soft(J,Fr,sig,ds=.4):
    """肉的中线：骨头折线用高斯核抹开（每个关节给一个宽度），弯度摊到关节前后，没有折角"""
    L=np.linalg.norm(np.diff(J,axis=0),axis=1); cum=np.r_[0,np.cumsum(L)]; n=int(round(cum[-1]/ds)); S=np.arange(n+1)*ds; sg=Pc(cum,sig)(S)
    e=40; u=np.arange(-int(e/ds),n+int(e/ds)+1)*ds; k=np.clip(np.searchsorted(cum,u,'right')-1,0,len(L)-1); X=J[k]+np.array([Fr[q][:,0] if q else (J[1]-J[0])/L[0] for q in k])*(u-cum[k])[:,None]; D=np.array([Fr[q][:,2] for q in k])
    w=np.exp(-.5*((S[:,None]-u[None])/sg[:,None])**2); w/=w.sum(1,keepdims=True); C=w@X; T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); d=w@D; d-=T*(d*T).sum(1,keepdims=True); d/=np.linalg.norm(d,axis=1,keepdims=True)
    return C,np.stack([T,np.cross(d,T),d],2),S,cum
def pads(base,b):
    """掌面：渐收的底子上加几块软垫 (中心, 宽, 厚)"""
    return lambda s:base(s)+sum(a*np.exp(-((s-c)/w)**2) for c,w,a in b)
def prof(x,y):
    f=Pc(x,y); a,b=x[0],x[-1]; return lambda s: f(np.clip(s,a,b))
def seg(pts,rw,rd,rp=None,up=(0,0,1),ex=2.0,cap=(None,None),ds=.8):
    """直/折的软条：pts 若干点，rw/rd/rp 每点半宽、背厚、掌厚"""
    pts=np.array(pts,float); L=np.linalg.norm(np.diff(pts,axis=0),axis=1); c=np.r_[0,np.cumsum(L)]; S=np.arange(0,c[-1]+ds/2,ds); f=Pc(c,pts); C=f(S); T=f(S,1); T/=np.linalg.norm(T,axis=1,keepdims=True)
    up=np.broadcast_to(np.array(up,float),T.shape); D=up-T*(T*up).sum(1,keepdims=True); D/=np.linalg.norm(D,axis=1,keepdims=True); F=np.stack([T,np.cross(D,T),D],2)
    g=lambda r:prof(c,np.broadcast_to(np.array(r,float),len(pts)).astype(float)); return Sweep(C,F,S,g(rw),g(rd),g(rp if rp is not None else rd),ex,cap)
SC=.90                                        # 定下的大小：整体缩到 0.90
RX=-8.                                        # 腕口所在的 x
# ---- 尺寸表
W={'食':(7.9,7.2,6.35),'中':(8.1,7.35,6.45),'无':(7.75,6.95,6.15),'小':(6.75,6.05,5.4),'拇':(8.6,8.2,7.75)}      # 半宽：指根、近指间、远指间
class Hand:
    def __init__(s,**kw):
        s.R=A.rays(**kw); s.f={}; R=s.R
        for k in '食中无小':
            J,Fr=R[k]; w0,w1,w2=W[k]; tip=7.2 if k!='小' else 6.3; J=J.copy(); J[-1]=J[-1]-Fr[-1][:,0]*tip; b0=15.; tm=(J[1]-J[0])/np.linalg.norm(J[1]-J[0]); J[0]=J[1]-tm*b0
            C,F,S,c=soft(J,Fr,[5,5.5,3.6,3.2,3]); c=c[1:]; S0=S; S=S-b0; c=c-b0; L1,L2,L3=c[1],c[2],c[3]; m1=(L1+0)/2; m2=(L1+L2)/2
            
            # 每节基本直而饱满，转折只在关节那一小段；关节处极轻的宽窄变化，指腹每节一块软垫
            X=[-b0,0,L1*.28,L1*.58,L1,(L1+L2)/2,L2,(L2+L3)/2,L3]; M=(L1+L2)/2; q_=w1/6.8; wa=w0*.42+w1*.58; wb=(w1+w2)/2
            hw=prof(X,[w0*1.0,w0*1.04,w0*.99,wa*.955,w1*1.015,wb*.952,w2*1.005,w2*.955,w2*.80])
            hd=prof(X,[w0*1.0,w0*1.30,w0*1.02,wa*.92,w1*.985,wb*.90,w2*.92,w2*.79,w2*.60])
            hp=pads(prof(X,[w0*1.2,w0*1.26,w0*1.19,wa*1.07,w1*.98,wb*.99,w2*.93,w2*.93,w2*.78]),[(L1*.62,L1*.20,.55*q_),(M,(L2-L1)*.26,.52*q_),(L2+(L3-L2)*.58,5.4,.68*q_)])
            s.f[k]=Sweep(C,F,S0,*[(lambda g:lambda x:g(x-b0))(g) for g in (hw,hd,hp)],(2.05,2.35),(14,tip)); s.f[k].c=c+b0; s.f[k].b=b0
        J,Fr=R['拇']; w0,w1,w2=W['拇']; tip=7.2; J=J.copy(); J[-1]=J[-1]-Fr[-1][:,0]*tip; C,F,S,c=soft(J,Fr,[5,5.5,4,3])
        L1,L2,L3=c[1],c[2],c[3]; X=[0,L1*.5,L1,(L1+L2)/2,L2,(L2+L3)/2,L3]
        s.f['拇']=Sweep(C,F,S,prof(X,[7.8,8.0,w0,w0*.965,w1,w2*1.01,w2*.84]),prof(X,[6.8,7.0,7.2,6.7,6.4,5.3,3.7]),pads(prof(X,[8.4,8.4,8.2,7.6,7.1,6.9,5.8]),[((L1+L2)/2,6.5,.5),(L2+(L3-L2)*.6,5.8,.8)]),(2.05,2.35),(6,tip)); s.f['拇'].c=c
        s.palm=s.mk()
    def mk(s):
        R=s.R; P={k:v[0] for k,v in R.items()}; F={k:v[1] for k,v in R.items()}
        o=[]
        wr=seg([(-16,0,0),(-8,0,0),(0,-.2,.0),(11,-1.2,-.2),(25,-1.2,-.4)],[22.2,22.2,21.8,21.2,21.6],[16.3,16.3,15.6,14.0,12.4],[16.3,16.3,15.8,14.8,13.8],up=(0,0,1),ex=2.1,cap=(3,10)); o.append((wr,10))
        for k,w,hd,hp in (('食',8.4,8.6,10.6),('中',9.4,8.8,10.2),('无',9.2,8.6,10.4),('小',7.6,8.0,10.4)):
            b,m=P[k][0],P[k][1]; t=(m-b)/np.linalg.norm(m-b); d=F[k][0][:,2]; q=m+F[k][1][:,0]*4-F[k][1][:,2]*1.0
            o.append((seg([b,b*.5+m*.5,m,q],[w-1.5,w-.8,w-.4,w-2.5],[hd+.4,hd-.2,hd-.8,hd-3.2],[hp,hp-1,hp,hp-.8],up=d,ex=2.2,cap=(7,8)),9.5))
        # 指根下的肉垫：沿横弓一条
        pad=[P[k][1]+F[k][1][:,0]*6.8-F[k][1][:,2]*5.2 for k in '食中无小']; n=[F[k][1][:,2] for k in '食中无小']
        o.append((seg(pad,[8.4,9.8,9.8,7.6],[4.5,5,5,4.2],[10.8,10.4,10.6,10.0],up=(0,0,1),ex=2.1,cap=(4.2,3.4)),9))
        # 小指侧肉垫（小鱼际）
        m5=P['小']; o.append((seg([(9,9.0,-5.2),(23,14.5,-6.6),(39,20.2,-7.8),(56,25.0,-7.4)],[8.6,11.2,10.6,8.0],[8,8,8,7],[11.4,13.0,11.2,8.4],up=(0,-.25,1),cap=(7,7)),9))
        # 拇指根的肉（大鱼际）：从腕前往拇指掌指关节，厚在掌侧
        t=P['拇']; f0=F['拇'][0]; pal=np.array([.05,.55,-.83]); pal/=np.linalg.norm(pal)
        o.append((seg([(4.5,-11.8,-5.8),t[0]*.62+t[1]*.38+pal*5.5,t[0]*.25+t[1]*.75+pal*4.5,t[1]+f0[:,0]*3+pal*1],[8.2,13.0,11.8,7.6],[8.0,8.6,7.8,6.4],[9.0,14.4,12.4,7.2],up=-pal,cap=(8,6)),9))
        # 虎口：掌骨一二之间的薄片
        i=P['食']; mc=lambda u:i[0]*(1-u)+i[1]*u; tm=lambda u:t[0]*(1-u)+t[1]*u
        for u,v,r in ((.35,.45,5.6),(.60,.75,4.6),(.80,.98,3.6)):
            a,b=mc(u)+[0,-3,-3],tm(v); o.append((seg([a,(a+b)/2+[0,0,0],b],[7,6.5,7],[r+1,r,r+1],up=(-.1,-.45,.85),cap=(5,5)),9))
        s.parts=o
        # 指蹼
        s.web=[]
        for a,b in (('食','中'),('中','无'),('无','小')):
            fa,fb=s.f[a],s.f[b]; la,lb=fa.b+(fa.c[1]-fa.b)*.40,fb.b+(fb.c[1]-fb.b)*.40
            pa=[fa.C[int(la/.4)],fb.C[int((lb)/.4)]]; m=(pa[0]+pa[1])/2; da=(R[a][1][1][:,2]+R[b][1][1][:,2])/2; ta=(R[a][1][1][:,0]+R[b][1][1][:,0])/2
            if a=='无': m=(fa.C[int((fa.b+(fa.c[1]-fa.b)*.31)/.4)]+fb.C[int((fb.b+(fb.c[1]-fb.b)*.42)/.4)])/2
            s.web.append(seg([m-ta*9+da*1.5,m-ta*3-da*1.2,m-ta*2.2-da*4],[4.2,3.8,4.2],[3.0,3.2,3.4],up=ta,cap=(3,3)))
        # 掌心的凹
        s.hol=seg([(18,-3.5,-26.5),(32,-2.5,-25.5),(45,.5,-26)],[5,6.5,7.5],[12.0,14.0,12.0],up=(0,0,1),cap=(8,8))
        def f(X):
            d=None
            for g,k in o: v=g(X); d=v if d is None else smin(d,v,k)
            for w_ in s.web: d=smin(d,w_(X),5)
            return smax(d,-s.hol(X),10)
        return f
    def __call__(s,X,kf=5.0):
        d=s.palm(X); fd=None
        for k in '食中无小': v=s.f[k](X); fd=v if fd is None else smin(fd,v,1.2)
        d=smin(d,fd,kf); return smin(d,s.f['拇'](X),9)
def nets(f,lo,hi,h):
    """曲面网格化（surface nets）"""
    ax=[np.arange(a,b+h,h) for a,b in zip(lo,hi)]; sh=[len(a) for a in ax]; G=np.stack(np.meshgrid(*ax,indexing='ij'),-1).reshape(-1,3)
    if h<2.5:                                          # 先粗算一遍，只在皮肤附近细算
        from scipy.ndimage import map_coordinates
        c4=[np.arange(a-4,b+8,4.) for a,b in zip(lo,hi)]; Gc=np.stack(np.meshgrid(*c4,indexing='ij'),-1); Dc=f(Gc.reshape(-1,3)).reshape(Gc.shape[:3]); D=map_coordinates(Dc,((G-[c[0] for c in c4])/4).T,order=1); nr=np.abs(D)<4.5; D[nr]=f(G[nr])
    else: D=f(G)
    D=D.reshape(sh); s=D<0
    nx=np.zeros([n-1 for n in sh],int); acc=np.zeros(nx.shape+(3,)); I=np.stack(np.meshgrid(*[np.arange(n-1) for n in sh],indexing='ij'),-1).astype(float)
    E=[((0,0,0),(1,0,0)),((0,1,0),(1,1,0)),((0,0,1),(1,0,1)),((0,1,1),(1,1,1)),((0,0,0),(0,1,0)),((1,0,0),(1,1,0)),((0,0,1),(0,1,1)),((1,0,1),(1,1,1)),((0,0,0),(0,0,1)),((1,0,0),(1,0,1)),((0,1,0),(0,1,1)),((1,1,0),(1,1,1))]
    c=lambda o,A_:A_[o[0]:sh[0]-1+o[0],o[1]:sh[1]-1+o[1],o[2]:sh[2]-1+o[2]]
    for a,b in E:
        da,db=c(a,D),c(b,D); m=c(a,s)!=c(b,s); t=np.where(m,da/np.where(m,da-db,1),0)[...,None]; acc+=np.where(m[...,None],I+np.array(a)+(np.array(b)-np.array(a))*t,0); nx+=m
    k=nx>0; V=acc[k]/nx[k][:,None]*h+np.array(lo); id_=np.full(nx.shape,-1); id_[k]=np.arange(k.sum()); Fc=[]
    for d in range(3):
        u,v=(d+1)%3,(d+2)%3; sl=[slice(1,n-1) for n in sh]; sl[d]=slice(0,sh[d]-1); s0=s[tuple(sl)]; sl2=list(sl); sl2[d]=slice(1,sh[d]); s1=s[tuple(sl2)]
        idx=np.argwhere(s0!=s1); 
        for a in range(3): 
            if a!=d: idx[:,a]+=1
        out=s0[s0!=s1]; eu=np.eye(3,dtype=int)[u]; ev=np.eye(3,dtype=int)[v]; g=lambda q:id_[tuple(q.T)]
        q=np.stack([g(idx-eu-ev),g(idx-ev),g(idx),g(idx-eu)],1); q=np.where(out[:,None],q,q[:,::-1]); Fc.append(q)
    return V,np.concatenate(Fc)
if __name__=='__main__':
    H=Hand(); V,F=nets(H,(-9,-72,-62),(158,40,20),float(sys.argv[2]) if len(sys.argv)>2 else 1.0); np.savez(sys.argv[1],P=V,F=F); print(len(V),V.min(0).round(1),V.max(0).round(1))
