# 水手领、胸挡（教程 B2、B3）：从领口线往外拉出领面，前面收到 V 尖，后面方形
import numpy as np, pattern as pt, fit
# 外缘控制点（正面/背面投影），原图 02 量：肩处半宽 118、后片半宽 108、后片下沿 z 1.150
FR0=np.array([(0,1.1535),(.031,1.163),(.066,1.184),(.094,1.213),(.113,1.240),(.1185,1.252)]); FR0[:,1]+=fit.DZ; BKW=(.1185,.109) if fit.OLD else (.1145,.107); BKZ=1.150+fit.DZ
NF,NS,NB=22,10,16                 # 前边、后片侧边、后片下边 的格数（半边）
NT=14                             # 领宽方向
COLTOP=1.271                      # 领口翻折的最高处（原图 02：贴着脖子两侧，离下巴约 2.5 厘米）
STAND=.009                        # 领口翻折立起的高度
def crv(P,n,it=4):
    P=np.asarray(P,float)
    for _ in range(it): Q=np.empty((2*len(P)-2,P.shape[1])); Q[0::2]=.75*P[:-1]+.25*P[1:]; Q[1::2]=.25*P[:-1]+.75*P[1:]; P=np.r_[P[:1],Q,P[-1:]]
    return pt.resample(P,n)
def build(neckF,neckB,hit):
    """neckF：V 尖→颈侧，neckB：颈侧→后领中（3D）；hit(p,dir)->衣身外表面点。返回半边网格 [沿领口, 往外] 和固定行"""
    FR=FR0.copy()
    if not fit.OLD: FR[-2,0],FR[-1,0]=.108,.1140
    #                                             # 肩头比原图低时，领外缘跟着落到衣身上
    for i in range(len(FR)):
        h=hit((FR[i,0],fit.YS-.008,1.45),(0,0,-1)); 
        if h is not None: FR[i,1]=min(FR[i,1],h[2]+(.004 if fit.OLD else .0025)-((.010 if fit.OLD else .003) if i==len(FR)-2 else 0))
    nt=NF+NS+NB; f=crv(FR,NF)
    ys=fit.YS-.008                                             # 肩线
    O=[]
    for i,(x,z) in enumerate(f):                               # 前外缘：从前方投到衣身
        h=hit((x,-.5,z),(0,1,0)); y=h[1] if h is not None else ys; O.append((x,min(y-.006,ys) if i<NF else ys,z))
    O=np.array(O); O[-1,1]=ys; k=slice(NF-6,NF+1); t=np.linspace(0,1,7)[:,None]; O[k]=O[k]*(1-t**2)+pt.lerp(O[NF-6],(FR[-1,0],ys,FR[-1,1]+.002),6)*t**2
    # 后片：两侧和下沿都贴着后背（衣身外 5 毫米），正面看下沿是一条水平直线，两角跟着背往前收，不悬空
    def bk(x,z,g=.005):
        h=hit((x,.5,z),(0,-1,0)); return None if h is None else h[1]+g
    zs=np.linspace(FR[-1,1]-.004,BKZ,NS+1); xs=np.interp(np.linspace(0,1,NS+1),[0,.3,1],[BKW[0],BKW[0]-.002,BKW[1]]); ysd=[bk(x,z) for x,z in zip(xs,zs)]; ysd=[ysd[-1] if y is None else y for y in ysd]
    side=np.stack([xs,ysd,zs],1); side[0]=O[-1]; yb_=np.array([bk(x,BKZ) for x in np.linspace(BKW[1],0,NB+1)]); bot=np.stack([np.linspace(BKW[1],0,NB+1),yb_,np.full(NB+1,BKZ)],1)
    for _ in range(30):
        side[1:-1,1]=.25*side[:-2,1]+.5*side[1:-1,1]+.25*side[2:,1]; b_=bot[:,1].copy(); b_[1:-1]=.25*b_[:-2]+.5*b_[1:-1]+.25*b_[2:]; b_[-1]=.5*b_[-1]+.5*b_[-2]; bot[:,1]=np.maximum(b_,bot[:,1]-.0005)
    side[-1]=bot[0]
    O=np.r_[O,side[1:],bot[1:]]
    # 领口线重新分点：前边、后侧边（绕颈侧到后面三分之一）、后下边
    N=np.r_[neckF,neckB[1:]]; sF=pt.plen(neckF); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(N,axis=0),axis=1))]; tot=L[-1]
    u=np.r_[np.linspace(0,sF*1.0,NF+1),np.linspace(sF,sF+(tot-sF)*.42,NS+1)[1:],np.linspace(sF+(tot-sF)*.42,tot,NB+1)[1:]]
    N=np.stack([np.interp(u,L,N[:,k]) for k in range(3)],1)
    st=float(np.clip(COLTOP-neckF[-1,2],STAND,.019)) if fit.OLD else .0085; lift=.014 if fit.OLD else .0065; h=st*np.clip(u/sF,0,1)**1.5; G=np.empty((nt+1,NT+1,3)); up=np.array((0,0,1.))
    for i in range(nt+1):
        d=O[i]-N[i]; w=np.linalg.norm(d); dh=d/(w+1e-9); dh=dh*(1,1,0); dh/=np.linalg.norm(dh)+1e-9
        roll=[N[i],N[i]+up*h[i]*.65+dh*h[i]*.05,N[i]+up*h[i]*1.05+dh*h[i]*.35,N[i]+up*h[i]*1.0+dh*h[i]*.95]
        m=.5*(N[i]+O[i])+up*(lift if w>.03 else 0); t=np.linspace(0,1,40)[:,None]; q=roll[3]*(1-t)**2+2*m*t*(1-t)+O[i]*t*t
        q=pt.resample(q,NT-3) if w>1e-3 else np.repeat(O[i][None],NT-2,0); G[i]=np.r_[roll[:3],q]
        if i==0: G[i]=pt.lerp(N[i]+(0,-.001,.0005),O[i],NT)
    return G
def dickey(neckF,surf,nx=16,nz=12,top=1.226+fit.DZ,under=.014,low=1.132+fit.DZ):
    """胸挡：V 里面一块，上沿微弧，两边和下面塞进衣襟里"""
    z=neckF[:,2]; x=neckF[:,0]; G=np.empty((nz+1,nx+1,3))
    for j in range(nx+1):
        s=-1+2*j/nx; zt=top-.009*s*s
        for i in range(nz+1):
            zz=low+(zt-low)*i/nz; w=np.interp(zz,z,x)+under*(1 if zz>z[0] else np.clip((zz-low)/(z[0]-low),.25,1)); X=s*w; y=surf(X,zz); G[i,j]=(X,y-.0035,zz)
    for _ in range(6): G[1:-1,1:-1,1]=.25*(G[2:,1:-1,1]+G[:-2,1:-1,1]+G[1:-1,2:,1]+G[1:-1,:-2,1])
    return G
def grid_faces(I): return np.stack([I[:-1,:-1],I[:-1,1:],I[1:,1:],I[1:,:-1]],-1).reshape(-1,4)
def full(G):
    """半边网格镜像成整条（后中共点），V 尖两边各自一条边"""
    M=G[::-1][1:]*(-1,1,1); A=np.concatenate([G,M],0); m,n=A.shape[:2]; return A.reshape(-1,3),grid_faces(np.arange(m*n).reshape(m,n)),np.arange(m*n).reshape(m,n)
