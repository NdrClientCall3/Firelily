# 多视角拟合：轮廓 + 特征点 + 平滑。未知量是半边控制点；相机角同时反推
import numpy as np, json
from math import *
import cc, cams, masks
def proj_mat(v):
    t,p=radians(v['yaw']),radians(v['pitch']); s=v['scale']
    # u=u0+s*(X cos+f sin); depth=f cos-X sin; v=v0-s*(Z cosp - depth sinp)
    a=np.array([cos(t),sin(t),0])*s; d=np.array([-sin(t),cos(t),0]); b=-s*(np.array([0,0,1])*cos(p)-d*sin(p))
    w=d*cos(p)+np.array([0,0,1])*sin(p); return a,b,w
def contours():
    """参考轮廓点（全图坐标）和朝外法线"""
    d=np.load('tmp/sil2.npz'); o={}
    for v,c in cams.CAM.items():
        m=d[v].astype(float); g=m
        for _ in range(3):
            g=np.pad(g,1,'edge'); g=(g[:-2,1:-1]+g[2:,1:-1]+g[1:-1,:-2]+g[1:-1,2:]+4*g[1:-1,1:-1])/8
        gy,gx=np.gradient(g); e=(np.abs(g-.5)<.2)&(np.hypot(gx,gy)>.12); y,x=np.where(e)
        n=-np.stack([gx[y,x],gy[y,x]],1); L=np.linalg.norm(n,axis=1,keepdims=True); 
        off=(g[y,x]-.5)/L[:,0]; n/=L; p=np.stack([x,y],1)+n*off[:,None]+np.array(c['box'])   # 亚像素
        # 剪影比真实边线内缩 0.5 像素
        k=np.ones(len(p),bool)
        for a,b,s,t in masks.SKIP[v]: k&=~((p[:,0]>a)&(p[:,0]<b)&(p[:,1]>s)&(p[:,1]<t))
        k&=(x>2)&(x<397)&(y<596)
        p=p[k]; n=n[k]
        # 每 3 像素抽一个
        key=np.unique((p//3).astype(int),axis=0,return_index=True)[1]; o[v]=(p[key],n[key])
    return o
class Fit:
    def __init__(s,n,F,center,names,land,levels=2):
        s.S=cc.Surf(n,F,center,levels); s.n=n; s.names=names; s.I={k:i for i,k in enumerate(names)}; s.center=center; s.land=land; s.C=contours()
        E=cc.edges_of(s.S.F0); N=s.S.N0; A=np.zeros((N,N))
        for (a,b) in E: A[a,b]=A[b,a]=1
        bv={v for e,f in E.items() if len(f)==1 for v in e}
        for v in bv:                                   # 边界点只和边界邻居求平均
            for w in np.where(A[v])[0]:
                if len(E[(min(v,w),max(v,w))])>1: A[v,w]=0
        s.L=np.eye(N)-A/A.sum(1,keepdims=True)
        Cx=np.zeros((N,n));Cy=np.zeros((N,n)); sg=np.ones(N); mp=s.S.mp
        for i in range(n): Cx[i,i]=1;Cy[i,i]=1
        for i,j in mp.items():
            if j!=i: Cx[j,i]=-1;Cy[j,i]=1
        for c in center: Cx[c,c]=0
        s.Cx,s.Cy=Cx,Cy
    def silpts(s,V,v,Fn):
        a,b,w=proj_mat(v); fw=Fn@w; S=s.S; f1=fw[S.ef[:,0]]; f2=np.where(S.ef[:,1]>=0,fw[S.ef[:,1]],-f1)
        k=np.where(f1*f2<=0)[0]; e=S.E[k]; t=np.where(S.ef[k,1]>=0,np.abs(f1[k])/(np.abs(f1[k])+np.abs(f2[k])+1e-9),.5)
        M=(V[e[:,0]]+V[e[:,1]])/2; nn=Fn[S.ef[k,0]]+np.where(S.ef[k,1:2]>=0,Fn[S.ef[k,1]],0)
        nu=np.stack([nn@a,nn@b],1); 
        # 边界边：用边的垂线，朝外由后面的匹配决定正负
        bd=S.ef[k,1]<0; d=V[e[:,1]]-V[e[:,0]]; du=np.stack([d@a,d@b],1); perp=np.stack([-du[:,1],du[:,0]],1); nu[bd]=perp[bd]
        nu/=np.linalg.norm(nu,axis=1,keepdims=True)+1e-9
        uv=np.stack([M@a+v['u0'],M@b+v['v0']],1); return e,uv,nu,bd
    def match(s,V,Fn,vn,maxd):
        v=cams.CAM[vn]; e,uv,nu,bd=s.silpts(V,v,Fn); c,n=s.C[vn]
        D=((c[:,None]-uv[None])**2).sum(2); dot=n@nu.T; dot[:,bd]=np.abs(dot[:,bd]); D=D+np.where(dot<.75,1e6,0)+(1-dot)*80
        j=D.argmin(1); k=D[np.arange(len(c)),j]<maxd**2
        r=((c-uv[j])*n).sum(1); return e[j[k]],c[k],n[k],r[k],k
    def residual(s,P):
        V=s.S.pos(P); Fn=s.S.fnormal(V); o={}
        for vn in cams.CAM:
            if len(s.C[vn][0])==0: continue
            _,_,_,r,k=s.match(V,Fn,vn,40); o[vn]=(np.sqrt((r**2).mean()),np.percentile(np.abs(r),95),k.mean())
        return o
    def cam_step(s,P,views,free,land_w=.3):
        """views: {名: [可变参数]}"""
        V=s.S.pos(P); Fn=s.S.fnormal(V)
        for vn,fr in free.items():
            for _ in range(6):
                v=cams.CAM[vn]; e,c,n,r,k=s.match(V,Fn,vn,30); M=(V[e[:,0]]+V[e[:,1]])/2
                Lp=[(s.vpos(V,nm),uv) for nm,uv in masks.LM.get(vn,{}).items()]
                def res(q):
                    a,b,w=proj_mat(q); uv=np.stack([M@a+q['u0'],M@b+q['v0']],1); R=[((c-uv)*n).sum(1)/sqrt(len(c))]
                    if Lp:
                        X=np.array([x for x,_ in Lp]);U=np.array([u for _,u in Lp]); R.append(land_w*((U-np.stack([X@a+q['u0'],X@b+q['v0']],1)).ravel())/sqrt(len(Lp)))
                    return np.concatenate(R)
                r0=res(v); J=[]
                for p in fr:
                    q=dict(v); h={'scale':.002}.get(p,.1); q[p]+=h; J.append((res(q)-r0)/h)
                J=np.array(J).T; d=np.linalg.lstsq(J.T@J+np.diag([1e-6]*len(fr)),-J.T@r0,rcond=None)[0]
                for p,x in zip(fr,d): v[p]=float(v[p]+x)
    def vpos(s,V,nm):
        i=s.I[nm.lstrip('-')]; i=s.S.mp[i] if nm[0]=='-' else i; return V[i]
    def step(s,P,wv,wl=.5,wdev=1.,wfair=0.,fair=None,maxd=25,wlv={},anchor=0.02,hub=3.,land=None,photo=None):
        """一次线性化求解。wv: 视角权重；wdev: 位移平滑；wfair/fair: 绝对平滑的点和权重"""
        n=s.n; S=s.S; V=S.pos(P); Fn=S.fnormal(V); ATA=np.zeros((3*n,3*n)); ATb=np.zeros(3*n)
        def add(A,b,w):
            nonlocal ATA,ATb
            if np.ndim(w)==0: w=np.full(len(b),w)
            Aw=(A*w[:,None]).astype(np.float32); ATA+=Aw.T@Aw; ATb+=Aw.T@(b*w)
        for vn,w in wv.items():
            if not w: continue
            e,c,nn,r,k=s.match(V,Fn,vn,maxd); v=cams.CAM[vn]; a,b,_=proj_mat(v); g=nn[:,:1]*a[None]+nn[:,1:]*b[None]
            mx=(S.Mx[e[:,0]]+S.Mx[e[:,1]])/2; my=(S.My[e[:,0]]+S.My[e[:,1]])/2
            A=np.concatenate([mx*g[:,:1],my*g[:,1:2],my*g[:,2:]],1); hb=np.minimum(1,hub/np.maximum(np.abs(r),1e-6))**.5
            add(A,r+A@P.T.ravel(),w*hb)
        if photo is not None:
            import photo as ph
            for vn,w in photo['w'].items():
                A,b,i=ph.rows(S,P,vn,photo['pat'],photo['C'])
                if n>800: j=np.random.permutation(len(b))[:len(b)*2//5]; A,b,i=A[j],b[j],i[j]; w=w*1.58
                rr=np.abs(b); add(A,b+A@P.T.ravel(),w/(1+(rr/.08)**2)**.5*photo.get('vw',np.ones(len(V)))[i])
        # 特征点：land = [(名, (X或None,f或None,Z或None), 权重)]
        LL=land if land is not None else s.land
        for ax in range(3):
            L=[(s.I[nm],t[ax],w) for nm,t,w in LL if t[ax] is not None]
            if not L: continue
            ii,tt,ww=[np.array(z) for z in zip(*L)]; M=(S.Mx if ax==0 else S.My)[ii]; Aw=M*(ww*wl)[:,None]; sl=slice(ax*n,(ax+1)*n)
            ATA[sl,sl]+=Aw.T@Aw; ATb[sl]+=Aw.T@(tt*ww*wl)
        for vn,w in wlv.items():
            a,b,_=proj_mat(cams.CAM[vn]); v=cams.CAM[vn]
            for nm,uv in masks.LM[vn].items():
                if nm.lstrip('-') not in s.I: continue
                i=s.I[nm.lstrip('-')]; i=S.mp[i] if nm[0]=='-' else i; mx,my=S.Mx[i],S.My[i]
                A=np.stack([np.concatenate([mx*g[0],my*g[1],my*g[2]]) for g in(a,b)]); bb=np.array([uv[0]-v['u0'],uv[1]-v['v0']]); rr=np.abs(bb-A@P.T.ravel()).max(); add(A,bb,w*min(1,3/max(rr,1e-6))**.5)
        for ax in range(3):
            sl=slice(ax*n,(ax+1)*n); LC=s.L@(s.Cx if ax==0 else s.Cy); A=LC*wdev; ATA[sl,sl]+=A.T@A; ATb[sl]+=A.T@(A@P[:,ax])
            if wfair:
                B=s.L@LC; fw=np.zeros(n) if fair is None else fair; full=np.concatenate([fw,np.zeros(S.N0-n)]); kk=full>0; A=B[kk]*(wfair*full[kk])[:,None]; ATA[sl,sl]+=A.T@A
        ATA+=np.eye(3*n)*anchor**2; ATb+=anchor**2*P.T.ravel()
        x=np.linalg.solve(ATA,ATb).reshape(3,n).T.copy(); x[s.center,0]=0; return x
def show(o): return ' '.join('%s %.2f/%.1f/%.2f'%(k,*v) for k,v in o.items())
def savecams(): 
    json.dump({k:{p:round(v[p],3) for p in('yaw','pitch','scale','u0','v0')} for k,v in cams.CAM.items()},open('cams.json','w'),indent=1)
