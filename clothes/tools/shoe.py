# 短袜、一字带平底鞋：全部从素体的脚量出来（左脚做好再镜像）
import numpy as np
from collar import crv, grid_faces
SOCK_Z=.158; SOCK_T=.0022; NSK=14                         # 袜口高（原图 03、S 图）、袜子厚、一圈格数
SH=dict(off=.0050,toe=.0070,heel=.0050,sole=.0115,heelz=.0165,lip=.0030,n=28)   # 鞋面离脚、鞋头余量、底厚、跟高、底边外沿、一圈格数
def leg_axis(P):
    """小腿下段到脚尖的一条弯轴：截面从水平转到竖直"""
    z=lambda a,b:P[(P[:,2]>a)&(P[:,2]<b)]; c=lambda q:np.array(((q[:,0].min()+q[:,0].max())/2,(q[:,1].min()+q[:,1].max())/2,0))
    top=c(z(SOCK_Z-.006,SOCK_Z+.006)); ank=c(z(.088,.100)); return top,ank
def sock_rays(P):
    """每圈给出 (圆心, 圈面两个方向)，由外往里打光线取表面"""
    top,ank=leg_axis(P); ft=P[P[:,2]<.09]; y0=ft[:,1].min(); R=[]
    hs=[SOCK_Z,SOCK_Z-.006,SOCK_Z-.012,.128,.108,.090]
    for h in hs: w=(h-.094)/(SOCK_Z-.094); c=ank+(top-ank)*w; c[2]=h; R.append((c,0.))
    piv=ank+(0,-.030,.074); n=8                                                        # 绕脚背弯折处转过去
    for k,a in enumerate(np.linspace(12,90,n)): R.append((None,a))
    out=[]; cx=lambda y:.5*sum(f(ft[np.abs(ft[:,1]-y)<.006][:,0]) for f in(np.min,np.max))
    for c,a in R:
        r=np.radians(a)
        if c is None: dirn=np.array((0,np.cos(r),-np.sin(r))); c=np.array((ank[0],piv[1],piv[2]))+dirn*.036; c[0]=cx(np.clip(c[1],y0+.02,.03))
        u=np.array((1.,0,0)); v=np.array((0,np.cos(r),-np.sin(r))); out.append((c,u,v))
    yy=np.linspace(-.075,y0+.016,4); 
    for y in yy: q=ft[np.abs(ft[:,1]-y)<.006]; out.append((np.array((cx(y),y,(q[:,2].min()+q[:,2].max())/2)),np.array((1.,0,0)),np.array((0,0,-1.))))
    return out
def sock(P,ray):
    R=sock_rays(P); G=np.empty((len(R),NSK,3)); last=None
    for i,(c,u,v) in enumerate(R):
        for k in range(NSK):
            a=2*np.pi*k/NSK; d=u*np.cos(a)+v*np.sin(a); h=ray(c+d*.09,-d); G[i,k]=(h if h is not None else c+d*.02)+d*SOCK_T
    for _ in range(2): G[1:-1]=.25*G[:-2]+.5*G[1:-1]+.25*G[2:]
    lip=G[:1]-(0,0,.006); 
    d=G[0]-G[0].mean(0); d[:,2]=0; d/=np.linalg.norm(d,axis=1)[:,None]; band=np.stack([G[0]-d*.0025-(0,0,.010),G[0]-d*.0015,G[0]+d*.0014+(0,0,.0004),G[0]+d*.0016-(0,0,.0095),G[2]+d*.0002]); G=np.r_[band,G[3:]]   # 袜口往里翻、外面一道边
    I=np.arange(G.shape[0]*NSK).reshape(-1,NSK); J=np.roll(I,-1,1); F=np.stack([I[:-1],I[1:],J[1:],J[:-1]],-1).reshape(-1,4)
    e=I[-1]; cap=[[e[k],e[k+1],e[NSK-2-k],e[NSK-1-k]] for k in range(NSK//2-1)]; return G.reshape(-1,3),np.r_[F,np.array(cap)]
def outline(P,n):
    """鞋底轮廓：脚的俯视凸包外放，鞋头更圆更长"""
    from fit import hull2
    ft=P[P[:,2]<.045]; H=hull2(ft[:,:2]); c=np.array(((ft[:,0].min()+ft[:,0].max())/2,(ft[:,1].min()+ft[:,1].max())/2)); a=np.linspace(0,2*np.pi,721)
    dx,dy=np.sin(a),-np.cos(a); U=np.stack([dx,dy],1); s=((H-c)@U.T).max(0); fr=np.clip(dy*-1,0,1); s=s+SH['off']+.0010+(SH['toe']+.004-SH['off'])*fr**2
    for _ in range(420): s=np.r_[s[-2:-1],s,s[1:2]]; s=.25*s[:-2]+.5*s[1:-1]+.25*s[2:]
    ds=np.gradient(s,a); q=c+np.stack([s*dx+ds*np.cos(a),s*dy+ds*np.sin(a)],1)        # 支撑函数 -> 曲线
    from pattern import resample; return resample(q,n)[:-1],c
def shoe(P,push):
    """鞋：底（有跟）、鞋面、口沿、带子。push(点,距离)->推到脚表面外"""
    n=SH['n']; O,c=outline(P,n); ft=P[P[:,2]<.10]; y0,y1=O[:,1].min(),O[:,1].max(); L=y1-y0; t=(O[:,1]-y0)/L                        # t 0 鞋头 1 鞋跟
    d=O-c; d/=np.linalg.norm(d,axis=1)[:,None]; sz=SH['sole']+(SH['heelz']-SH['sole'])*np.clip((t-.45)/.25,0,1)
    o3=lambda q,z:np.c_[q,np.broadcast_to(z,len(q))]; spring=.004*np.clip((.22-t)/.22,0,1)**1.5; lip=SH['lip']
    st=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1)); arch=.0045*st((t-.30)/.12)*st((.70-t)/.03); spring0=spring+arch
    ring=[o3(O+d*(lip*.6),spring0),o3(O+d*lip,spring0+.0025),o3(O+d*lip,sz+spring),o3(O+d*.0004,sz+spring+.0012)]
    # 鞋口：前沿在脚背中段，两侧低、后跟高
    ty=np.array([.43,.955]); a=np.arctan2(d[:,0],-d[:,1]); ca,sa=np.cos(a),np.sin(a); cy=y0+L*(ty[0]+ty[1])/2; ry=L*(ty[1]-ty[0])/2; w=np.interp(t,[.4,.65,1],[.028,.0265,.021])
    M=np.stack([c[0]+w*np.sign(sa)*np.abs(sa)**.8,cy-ry*np.sign(ca)*np.abs(ca)**.9],1); tm=(M[:,1]-y0)/L; mz=np.interp(tm,[.44,.55,.70,.85,.95],[.046,.040,.037,.043,.052]); mouth=np.c_[M,mz]
    base=o3(O,sz+spring+.0015); K=7; U=[]
    for k in range(1,K+1):
        s=(k/K)**1.7; q=base*(1-s)+mouth*s; q[:,2]=base[:,2]+(mouth[:,2]-base[:,2])*np.sin(s*np.pi/2)**(.42) ; U.append(q)
    U=np.array(U)
    for _ in range(3):
        X=np.concatenate([base[None],U]); X=.5*X+.25*(np.roll(X,1,1)+np.roll(X,-1,1)); U[:-1]=X[1:-1]*.5+.25*(X[:-2]+X[2:]); U=push(U.reshape(-1,3),SH['off']-.0012).reshape(U.shape); U[:-1]=.75*U[:-1]+.125*(np.roll(U[:-1],1,1)+np.roll(U[:-1],-1,1))
    X=U.copy()
    for _ in range(2):
        X=push(X.reshape(-1,3),SH['off']-.0012,True).reshape(U.shape); Y=np.concatenate([base[None],X]); Y=.6*Y+.2*(np.roll(Y,1,1)+np.roll(Y,-1,1)); X[:-1]=Y[1:-1]*.6+.2*(Y[:-2]+Y[2:]); X[-1,:,:2]=U[-1,:,:2]; X[-1,:,2]=.5*X[-1,:,2]+.5*mouth[:,2]
    X[1:-1]=push(X[1:-1].reshape(-1,3),SH['off']-.0012,True).reshape(X[1:-1].shape); U=X
    e=U[-1]; ce=e.mean(0); din=ce-e; din[:,2]=0; din/=np.linalg.norm(din,axis=1)[:,None]; top=[e+(0,0,.0010)+din*.0004,e+din*.0016,e+din*.0012-(0,0,.008)]
    A=np.concatenate([np.array(ring),U,np.array(top)]); I=np.arange(A.shape[0]*n).reshape(-1,n); J=np.roll(I,-1,1); F=np.stack([I[:-1],J[:-1],J[1:],I[1:]],-1).reshape(-1,4)
    b=I[0]; cap=[[b[k],b[n-1-k],b[n-2-k],b[k+1]] for k in range(n//2-1)]; V=A.reshape(-1,3); F=np.r_[F,np.array(cap)]
    # 带子：从内侧鞋口跨过脚背到外侧
    ys=y0+L*.60; i=[np.argmin(np.abs(e[:,1]-ys)+(np.sign(e[:,0]-c[0])!=s)) for s in(-1,1)]; p0,p1=e[i[0]]-(0,0,.010),e[i[1]]-(0,0,.010); m=12; S=[]
    for k in range(m+1):
        s=k/m; q=p0*(1-s)+p1*s; q=q+(0,0,.062*np.sin(np.pi*s)**.8)
        for y,dn in((-.0074,.0016),(-.0066,.0036),(.0066,.0036),(.0074,.0016)): S.append(np.r_[q+(0,y,0),dn])
    S=np.array(S); return (V,F),(S,m),e
