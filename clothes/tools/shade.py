# 衣服的明暗：代理法线 _PN（大面干净、像圆筒）＋ 几片画死的影子（贴在布面上的薄片，边沿利落，位置跟着布走）。
# 影片一共这几种：腋下两侧、蝴蝶结投影、领子下沿、后背一笔弧、身侧两道斜褶。其余留白。
import numpy as np
from collar import crv
from fit import DZ
def unit(v): return v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
def smooth(X,E,n):
    A,B=E.T; m=len(X); d=np.bincount(A,minlength=m)+np.bincount(B,minlength=m)
    for _ in range(n): X=.5*X+.5*np.stack([np.bincount(A,X[B,j],m)+np.bincount(B,X[A,j],m) for j in range(X.shape[1])],1)/d[:,None]
    return X
def edges(F): e=np.sort(np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,3]],F[:,[3,0]]],1); return np.unique(e,axis=0)
def shirt_pn(P,F,reg,al,A0,AD):
    """衣身：按横截面椭圆的朝外方向，只留一点上下倾；袖子：绕上臂中线的圆柱方向；袖窿处渐变"""
    z=P[:,2]; b=np.abs(reg)<.5; q=P[b]; zz=np.linspace(q[:,2].min(),q[:,2].max(),24); cy=np.array([np.mean([p[:,1].min(),p[:,1].max()]) if len(p:=q[np.abs(q[:,2]-t)<.012]) else 0 for t in zz]); 
    cy=np.convolve(np.r_[[cy[0]]*4,cy,[cy[-1]]*4],np.ones(9)/9,'valid'); hx,hy=.112,.092
    T=unit(np.stack([P[:,0]/hx**2,(P[:,1]-np.interp(z,zz,cy))/hy**2,np.interp(z-DZ,[1.10,1.20,1.29],[0,18,75])],1))
    S=np.zeros_like(T)
    for s in(1,-1): v=P-A0*(s,1,1); d=AD*(s,1,1); S+=unit(v-(v@d)[:,None]*d)*((reg*s)>.5)[:,None]
    w=np.clip(al/.45,0,1); w=(w*w*(3-2*w))[:,None]*(np.abs(reg)>.5)[:,None]; N=unit(T*(1-w)+S*w); return unit(smooth(N,edges(F),10))
def soften(PN,P,F,k,n=14):
    a,b,c,d=(P[F[:,i]] for i in range(4)); fn=np.cross(c-a,d-b); N=np.zeros_like(P); [np.add.at(N,F[:,i],fn) for i in range(4)]; N=unit(N); s=np.sign((N*PN).sum()); k=np.broadcast_to(k,(len(P),))[:,None]; return unit(PN*(1-k)+unit(smooth(N*s,edges(F),n))*k)
def shorts_pn(P,F,zc,yc,leg):
    T=unit(np.stack([P[:,0]/.125**2,(P[:,1]-yc)/.085**2,np.zeros(len(P))],1)); sx=np.sign(P[:,0]); L=unit(np.stack([(P[:,0]-sx*leg[0])/leg[2]**2,(P[:,1]-leg[1])/leg[3]**2,np.zeros(len(P))],1)); w=np.clip((zc+.015-P[:,2])/.05,0,1)[:,None]; w=w*w*(3-2*w)*.6; return unit(smooth(unit(T*(1-w)+L*w),edges(F),12))
class Cast:
    """把画在正面 / 背面投影上的形状贴到布面上"""
    def __init__(s,tree,lift=.0005): s.t=tree; s.l=lift
    def at(s,x,z,front):
        from mathutils import Vector
        h=s.t.ray_cast(Vector((float(x),-.6 if front else .6,float(z))),Vector((0,1 if front else -1,0))); 
        return None if h[0] is None else np.array(h[0])+np.array((0,-s.l if front else s.l,0))
    def grid(s,G,front):
        """G：[i,j,(x,z)] → 贴面网格；个别打空的点用邻居补"""
        P=np.full(G.shape[:2]+(3,),np.nan)
        for i in range(G.shape[0]):
            for j in range(G.shape[1]):
                p=s.at(*G[i,j],front); 
                if p is not None: P[i,j]=p
        bad=np.isnan(P[...,0]); ys=np.nanmean(P[...,1]); P[bad]=np.stack([G[...,0],np.full(G.shape[:2],ys),G[...,1]],-1)[bad]; return P
def quad(G,front):
    m,n=G.shape[:2]; I=np.arange(m*n).reshape(m,n); F=np.stack([I[:-1,:-1],I[:-1,1:],I[1:,1:],I[1:,:-1]],-1).reshape(-1,4); P=G.reshape(-1,3); a,b,c=P[F[:,0]],P[F[:,1]],P[F[:,2]]; ny=np.cross(b-a,c-b)[:,1].sum(); return P,(F if (ny<0)==front else F[:,::-1])
def stroke(C,w0,cast,front,n=28,m=5,bias=0.):
    """一笔：中线 C（x,z），两头收尖，最宽 w0（半宽）"""
    c=crv(np.array(C,float),n,3); t=np.gradient(c,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; nr=np.stack([-t[:,1],t[:,0]],1); s=np.linspace(0,1,n+1); w=w0*np.sin(np.pi*s**(1-bias*.4))**.8
    return quad(cast.grid(c[:,None]+nr[:,None]*(w[:,None]*np.linspace(-1,1,m+1)[None])[...,None],front),front)
def valley(depth_xz,guide,win):
    """guide 附近真正凹得最深的线：depth_xz=(x,z,深度)。返回平顺的二次曲线，保证影子画在褶上"""
    x,z,d=depth_xz; g=np.array(guide,float); t=np.linspace(0,1,15); C=np.stack([np.interp(t,np.linspace(0,1,len(g)),g[:,k]) for k in(0,1)],1); dr=C[-1]-C[0]; dr/=np.linalg.norm(dr); nr=np.array((-dr[1],dr[0])); off=[]
    for c in C:
        q=np.stack([x,z],1)-c; a,b=q@dr,q@nr; k=(np.abs(a)<.006)&(np.abs(b)<win); off.append(0 if not k.any() else np.average(b[k],weights=np.clip(d[k],0,None)**3+1e-9))
    pf=np.polyfit(t,off,2); return C+nr*np.polyval(pf,t)[:,None]
def decals(P,F,reg,tree,hems,collar_edge,bowparts,depth):
    """返回 {名:(P,F)}。depth：每点比大面凹进去多少毫米"""
    C=Cast(tree); o={}; x,z,y=P[:,0],P[:,2],P[:,1]; bd=np.abs(reg)<.5; fr=bd&(y<-.03); bk=bd&(y>.0)
    # 后背一笔弧
    c=valley((x[bk],z[bk],depth[bk]),[(-.062,1.030),(-.030,1.013),(0,1.007),(.030,1.013),(.062,1.030)],.014); o['后背弧']=stroke(c,.0052,C,False,40,6)
    # 身侧斜褶
    for n,s in(('L',1),('R',-1)): c=valley((x[fr],z[fr],depth[fr]),[(s*.090,1.022),(s*.070,1.000),(s*.044,.984)],.010); o['斜褶'+n]=stroke(c[::s],.0042,C,True,28,5)
    # 蝴蝶结投影：翼和飘带的外形往右下错开（光从左上来）
    for k in('翼L','翼R'):
        G=bowparts[k]; H=G[...,[0,2]]+np.array((.0040,-.0072)); o['结影_'+k]=quad(C.grid(H,True),True)
    for k in('飘带L','飘带R'):
        G=bowparts[k]; H=G[2:,:,[0,2]]+np.array((.0036,-.0036)); o['结影_'+k]=quad(C.grid(H,True),True)
    # 领子下沿：前面窄、后面宽一点的一条
    E=collar_edge; f=E[:,1]<-.02; 
    for n,ix,fr_,w in(('前L',np.where(f&(E[:,0]>=-1e-6))[0],True,.0030),('前R',np.where(f&(E[:,0]<=1e-6))[0],True,.0030),('后',np.where((E[:,1]>.02)&(E[:,2]<E[:,2][E[:,1]>.02].min()+.004))[0],False,.0052)):
        q=E[ix][:,[0,2]]; q=q[np.argsort(q[:,0])]; q=q[np.r_[True,np.diff(q[:,0])>1e-5]]; q=crv(q,30,2) if len(q)>3 else q
        t=np.gradient(q,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]+1e-9; nr=np.stack([t[:,1],-t[:,0]],1); nr*=np.sign(-nr[:,1:2]-1e-9)*1.0; nr[nr[:,1]>0]*=-1
        s=np.linspace(0,1,len(q)); ww=w*np.clip(np.minimum(s,1-s)/.10,0,1)**.6 if n=='后' else w*np.clip(np.minimum(s,1-s)/.18,.0,1)
        G=q[:,None]+nr[:,None]*(np.linspace(-.35,1,5)[None]*ww[:,None])[...,None]; o['领影'+n]=quad(C.grid(G,fr_),fr_)
    return o
