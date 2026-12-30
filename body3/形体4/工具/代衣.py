# 代用的宽松短袖短裤：从身体的细分网格上取面、往外放松、垂直落下。只为看效果，不是正式衣服
import bpy,numpy as np
from mathutils import Vector
def _s(t): t=np.clip(t,0,1); return t*t*(3-2*t)
def grid(ob):
    dg=bpy.context.evaluated_depsgraph_get(); e=ob.evaluated_get(dg); me=e.to_mesh(); P=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',P); N=np.empty(len(P)); me.vertices.foreach_get('normal',N); F=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',F); k=len(me.polygons); mi=np.empty(k,np.int32); me.polygons.foreach_get('material_index',mi)
    assert len(F)==4*k; e.to_mesh_clear(); return P.reshape(-1,3).copy(),N.reshape(-1,3).copy(),F.reshape(-1,4).copy(),mi.copy()
def radius(P,F,mask,zq,th,yc):
    """某高度截面在各方向上的半径（用身体网格点近似）"""
    s=P[mask&(np.abs(P[:,2]-zq)<.012)]; a=np.arctan2(s[:,0],-(s[:,1]-yc)); r=np.hypot(s[:,0],s[:,1]-yc); g=np.linspace(-np.pi,np.pi,73); R=np.array([r[np.abs((a-q+np.pi)%(2*np.pi)-np.pi)<.13].max(initial=0) for q in g]); return np.interp(th,g,R)
def drape(P,F,mask,yc):
    """返回 (z 格, 身体半径表, 布挂下来的半径表)，按 73 个方向"""
    g=np.linspace(-np.pi,np.pi,73); zs=np.arange(.70,1.20,.01); T=np.stack([radius(P,F,mask,q,g,yc) for q in zs])
    for _ in range(3): T[:,:]=(np.roll(T,1,1)+2*T+np.roll(T,-1,1))/4; T[1:-1]=(T[:-2]+2*T[1:-1]+T[2:])/4
    T=np.maximum(T,.55*T+.45*np.stack([(np.roll(T,k,1)+np.roll(T,-k,1))/2 for k in(3,4,5)]).max(0))      # 布在凹沟上搭桥
    lowleg=zs<.79; T[lowleg]=np.maximum(T[lowleg],T[np.argmin(abs(zs-.79))]*.985)
    H=T.copy(); top=zs>1.16; H[top]=np.minimum(T[top],T[np.argmin(abs(zs-1.15))])
    for i in range(len(zs)-2,-1,-1): H[i]=np.maximum(T[i],H[i+1]-.0009)
    return zs,T,H
def legdrape(P,F,mask,cx,yc):
    """裤腿：以腿中心为轴的半径表。臀和大腿前最鼓处往下，布几乎直着垂"""
    g=np.linspace(-np.pi,np.pi,73); zs=np.arange(.58,.80,.01); T=np.stack([radius(P-[cx,0,0],F,mask,q,g,yc) for q in zs]); bad=T<.02; T[bad]=np.nan; T=np.where(np.isnan(T),np.nanmin(T,axis=1)[:,None],T)
    for _ in range(3): T=(np.roll(T,1,1)+2*T+np.roll(T,-1,1))/4; T[1:-1]=(T[:-2]+2*T[1:-1]+T[2:])/4
    H=T.copy()
    for i in range(len(zs)-2,-1,-1): H[i]=np.maximum(T[i],H[i+1]-.0034)
    return zs,T,H
def bil(zs,T,z,th):
    g=np.linspace(-np.pi,np.pi,73); u=np.clip((z-zs[0])/(zs[1]-zs[0]),0,len(zs)-1.001); i=u.astype(int); u=u-i; v=np.clip((th+np.pi)/(g[1]-g[0]),0,71.999); j=v.astype(int); v=v-j
    return (T[i,j]*(1-v)+T[i,j+1]*v)*(1-u)+(T[i+1,j]*(1-v)+T[i+1,j+1]*v)*u
def smooth(P,F,n,lam,fix=None):
    E=np.array([(a,b) for g in F for a,b in zip(g,list(g[1:])+[g[0]])]) if isinstance(F,list) else np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,3]],F[:,[3,0]]]); E=np.unique(np.sort(E,1),axis=0); c=np.bincount(E.ravel(),minlength=len(P))
    for _ in range(n):
        S=np.zeros_like(P); np.add.at(S,E[:,0],P[E[:,1]]); np.add.at(S,E[:,1],P[E[:,0]]); D=(S/np.maximum(c,1)[:,None]-P)*lam
        if fix is not None: D[fix]=0
        P=P+D
    return P
def cut(q,f,u,planes):
    """用平面裁边。planes: (点,法向,限定的点序号集合或 None)，法向一侧裁掉；新点借最近旧点的权重"""
    import bmesh
    from mathutils.kdtree import KDTree
    b=bmesh.new(); ly=b.verts.layers.int.new('i'); vs=[b.verts.new(p) for p in q]
    for v,k in zip(vs,u): v[ly]=int(k)
    for g in f: b.faces.new([vs[k] for k in g])
    for co,no,lim in planes:
        cv,nv=Vector(co),Vector(no).normalized()
        for v in b.verts:
            if lim is None or lim[v[ly]]:
                h=(v.co-cv).dot(nv)
                if abs(h)<.0024: v.co-=nv*h
        fs=[g for g in b.faces if lim is None or all(lim[v[ly]] for v in g.verts)]; geo=set(fs)|{e for g in fs for e in g.edges}|{v for g in fs for v in g.verts}
        r=bmesh.ops.bisect_plane(b,geom=list(geo),dist=1e-5,plane_co=co,plane_no=no,clear_outer=True)
        kd=KDTree(len(q)); [kd.insert(p,k) for k,p in enumerate(q)]; kd.balance()
        for v in r['geom_cut']:
            if isinstance(v,bmesh.types.BMVert): v[ly]=int(u[kd.find(v.co)[1]])
    b.verts.index_update(); Q=np.array([v.co[:] for v in b.verts]); U=np.array([v[ly] for v in b.verts]); G=[[v.index for v in g.verts] for g in b.faces]; b.free(); return Q,G,U
def make(ob,arm,袖=((.16,.01,1.077),(.38,0,-.92))):
    """arm: 细分点的手臂参数 t（肩 0 肘 1，不在手臂上为 -1），返回 [(名,点,面,原点序号)]"""
    P,N,F,mi=grid(ob); x,y,z=P.T; yc=-.012; th=np.arctan2(x,-(y-yc)); r=np.hypot(x,y-yc); a=arm; isa=a>-.5
    tor=~isa&(z>.66)&(z<1.285); out=[]
    # 上衣：贴着身体放松几毫米，往下按布的垂感搭：前面从胸廓最前点往下挂，后面顺进腰窝、再搭到臀上
    neck=1.249+.36*(y+.045); keep=(((z>.700)&~isa&(z<neck+.038))|(isa&(a<.68)))&(z>.700)
    ph,TR,TH=drape(P,F,tor,yc); lo=bil(ph,TR,z,th); hg=bil(ph,TH,z,th); c=np.cos(th); kf=np.where(c>0,.30+.26*c,.30+.20*c)      # 前 .56 侧 .30 后 .10
    want=lo+(.0085+.004*np.clip(1.05-z,0,.2)/.2)+(hg-lo)*kf; k=_s((1.165-z)/.07); Q=P+N*.0075; rr=np.maximum(want,r+.0065); rr=(r+.0075)*(1-k)+rr*k
    褶=sum(h*np.exp(-.5*((z-(z0+1.2*np.clip(np.abs(x),0,.09)**1.6*3))/w)**2) for z0,w,h in((.974,.0095,.0034),(.938,.0115,.0024))); rr=rr+褶*_s((y-yc)/.03)*_s((.095-np.abs(x))/.05)      # 腰窝里布堆出的几道浅褶，中间低两头高
    m=tor&(k>0); Q[m,0]=rr[m]*np.sin(th[m]); Q[m,1]=yc-rr[m]*np.cos(th[m])
    fl=np.where(isa,.006+.013*_s((a-.05)/.5),0); Q[isa]=(P+N*fl[:,None]+np.c_[np.zeros(len(P)),np.zeros(len(P)),-.010*_s((a-.1)/.5)*np.maximum(-N[:,2]+.3,0)])[isa]
    f=F[keep[F].all(1)]; out.append(('代衣_短袖',Q,f,5))
    # 短裤
    keep=(z<.95)&(z>.595)&~isa; Q=P+N*.004; t=np.clip((.84-z)/.22,0,1); side=np.sign(x); L=z<.745; cx=side*.060; cy=-.008
    L=(z<.80); lm=(~isa)&(x>.003); tl=np.arctan2(dxs:=(x-cx)*side,-(y-cy)); rl=np.hypot(x-cx,y-cy); zz,TL,HL=legdrape(P,F,lm,.060,cy); lo=bil(zz,TL,z,tl); hg=bil(zz,HL,z,tl); out_=_s((np.sin(tl)+.75)/.8)      # 往内侧不挂
    k=_s((.795-z)/.06); g=(rl+.005)*(1-k)+np.maximum(lo+.006+.007*t+(hg-lo)*.75*out_,rl+.005)*k; m=L&(rl>.02); Q[m,0]=(cx+side*g*np.sin(tl))[m]; Q[m,1]=(cy-g*np.cos(tl))[m]; in_=(z<.745)&(Q[:,0]*side<.004); Q[in_,0]=side[in_]*.004
    U=~L; Q[U]=(P+N*.0045)[U]
    gz=np.arange(.73,.95,.01); tb=(~isa)&(y>0)&(np.abs(x)<.065); yb=np.array([y[tb&(np.abs(z-q)<.012)].max() for q in gz])+.0045; b_=(y>.01)&(z>.735)&(z<.94)&~isa; Q[b_,1]+=((np.interp(z,gz,yb)-Q[:,1]).clip(0)*_s((.060-np.abs(x))/.030)*.85*_s((z-.735)/.02))[b_]      # 布在正中绷平，不陷进去
    f=F[keep[F].all(1)]; out.append(('代衣_短裤',Q,f,16)); R=[]
    for nm,Q,f,n in out:
        u,inv=np.unique(f,return_inverse=True); f=inv.reshape(-1,4); q=smooth(Q[u],f,n,.5); lk=~isa[u]&(z[u]<1.0); q[lk,2]=Q[u][lk,2]
        d=((q-P[u])*N[u]).sum(1); q=smooth(q+N[u]*np.maximum(.0045-d,0)[:,None],f,3,.4); q[lk,2]=Q[u][lk,2]
        if '短袖' in nm:
            c,m=np.array(袖[0]),np.array(袖[1]); pl=[((0,0,.822),(0,0,-1),None),((0,-.045,1.248),(0,-.34,1),None),(c,m,isa&(x>0)),(c*[-1,1,1],m*[-1,1,1],isa&(x<0))]
        else: pl=[((0,0,.612),(0,0,-1),None),((0,0,.935),(0,0,1),None)]
        q,f,u=cut(q,f,u,pl)
        if '短袖' in nm:                                        # 领口一圈顺成干净的线，略离开脖子
            c={}; [c.__setitem__((min(a,b),max(a,b)),c.get((min(a,b),max(a,b)),0)+1) for g in f for a,b in zip(g,g[1:]+g[:1])]; E=np.array([e for e,k in c.items() if k==1]); E=E[(q[E][:,:,2]>1.225).all(1)&(np.abs(q[E][:,:,0])<.085).all(1)]; bv=np.unique(E); m=np.bincount(E.ravel(),minlength=len(q))
            for _ in range(25):
                S=np.zeros_like(q); np.add.at(S,E[:,0],q[E[:,1]]); np.add.at(S,E[:,1],q[E[:,0]]); q[bv]+=.5*(S[bv]/m[bv][:,None]-q[bv])
            r=q[bv]-[0,q[bv][:,1].mean(),0]; r[:,2]=0; q[bv]+=.0045*r/np.linalg.norm(r,axis=1)[:,None]
            d0=np.min(np.linalg.norm(q[:,None]-q[bv][None],axis=2),1) if len(q)<40000 else None; kk=np.clip(1-d0/.016,0,1); kk[bv]=0; q0=smooth(q,f,8,.5,bv); q=q+(q0-q)*np.minimum(kk*2,1)[:,None]
        R.append((nm,q,f,u))
    return P,F,mi,R
def add(nm,P,F,col):
    me=bpy.data.meshes.new(nm); me.from_pydata(P.tolist(),[],F if isinstance(F,list) else F.tolist()); me.polygons.foreach_set('use_smooth',np.ones(len(F),bool)); o=bpy.data.objects.new(nm,me); bpy.context.scene.collection.objects.link(o); m=o.modifiers.new('厚','SOLIDIFY'); m.thickness=.0022; m.offset=1; me.materials.append(col); o.modifiers.new('滑','SUBSURF').levels=1; o.modifiers[-1].render_levels=1; return o
