# 坐的形变：lean（刚坐到凳上、身子还前倾）和 sit（坐直）。由 bind2.py 调用。
# 裙：把褶贴到 sim_sit.py 落稳的光滑布面上；短裤：先按骨头摆成坐姿，凳面以下压平、裤筒往腿上收。都换算回静止空间存成形状键
import numpy as np, json, skirt as sk
R='G:/Firelily_game/model3d/clothes/'; G_=None
def grid():
    global G_
    if G_ is None: G_=dict(np.load(R+'tmp/sit_grid.npz'))
    return G_
def samp(G,u,t):
    """布面上取点：u 绕一圈 0..1，t 从腰到摆 0..1（都可带小数），三次插值"""
    nt,nu=G.shape[0]-1,G.shape[1]; a=np.clip(t,0,1)*nt; i=np.minimum(a.astype(int),nt-1); p=a-i; b=(u%1)*nu; j=b.astype(int); q=b-j
    cw=lambda x:np.stack([-.5*x+x*x-.5*x**3,1-2.5*x*x+1.5*x**3,.5*x+2*x*x-1.5*x**3,-.5*x*x+.5*x**3],-1); wi,wj=cw(p),cw(q); O=np.zeros((len(u),3))
    for k in range(4):
        r=i+k-1; lo=r<0; hi=r>nt; rr=np.clip(r,0,nt)
        for l in range(4):
            c=(j+l-1)%nu; v=G[rr,c].copy(); v[lo]=2*G[0,c[lo]]-G[1,c[lo]]; v[hi]=2*G[nt,c[hi]]-G[nt-1,c[hi]]; O+=(wi[:,k]*wj[:,l])[:,None]*v
    return O
def normals(G,u,t,h=.004):
    a=samp(G,u+h,t)-samp(G,u-h,t); b=samp(G,u,np.minimum(t+h*2,1))-samp(G,u,np.maximum(t-h*2,0)); n=np.cross(a,b); n/=np.linalg.norm(n,axis=1)[:,None]+1e-12; return n,a/(np.linalg.norm(a,axis=1)[:,None]+1e-12)
def pleat_uv():
    """裙片每个点在圈上的位置 u、离外圈的深度 d、裙长位置 t（和 skirt.build 同一套）"""
    U=[];D=[];T=[]
    for r in range(sk.NR+1):
        t=r/sk.NR; q=[sk.pleat(t,i) for i in range(sk.N)]; u=np.concatenate([sk.ED[i]+q[i][:,0]*sk.WD[i] for i in range(sk.N)]); U.append(u+.5/sk.N); D.append(np.concatenate([q[i][:,1] for i in range(sk.N)])); T.append(np.full(len(u),t))
    return np.concatenate(U),np.concatenate(D),np.concatenate(T)
def place(nm,u,d,t,BVH):
    """nm 时刻的世界坐标：布面往外抬一点，褶的深度按离身体还有多少空压扁"""
    from mathutils import Vector
    lift=.0058+.0034*np.clip((t-.45)/.25,0,1); G=grid()[nm]; X=samp(G,u,t); n,_=normals(G,u,t); c=G.mean((0,1)); s=np.sign(((X-c)*n).sum()); n=n*s; k=np.clip(t/.06,0,1)
    room=np.array([(lambda h:h[3] if h[0] is not None else .03)(BVH.find_nearest(Vector(x),.03)) for x in X]); m=np.clip(room+lift-.0035,.004,.015); dd=m*(1-np.exp(-np.maximum(d,0)*.62/m))+np.minimum(d,0); Y=X+n*((lift-dd)*k-d*(1-k))[:,None]; SZ=grid()['box'][4]; B=grid()['box']
    on=(Y[:,0]>B[0])&(Y[:,0]<B[1])&(Y[:,1]>B[2])&(Y[:,1]<B[3]); Y[on,2]=np.maximum(Y[on,2],SZ+.0012+np.clip(.006-dd[on],0,.006)*.35); return Y,n
def torest(nm,Y): M=grid()['H_'+nm]; return (Y-M[:3,3])@M[:3,:3]
