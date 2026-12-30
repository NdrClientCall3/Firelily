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
        fs=[g for g in b.faces if lim is None or all(lim[v[ly]] for v in g.verts)]; geo=set(fs)|{e for g in fs for e in g.edges}|{v for g in fs for v in g.verts}
        r=bmesh.ops.bisect_plane(b,geom=list(geo),dist=1e-5,plane_co=co,plane_no=no,clear_outer=True)
        kd=KDTree(len(q)); [kd.insert(p,k) for k,p in enumerate(q)]; kd.balance()
        for v in r['geom_cut']:
            if isinstance(v,bmesh.types.BMVert): v[ly]=int(u[kd.find(v.co)[1]])
    b.verts.index_update(); Q=np.array([v.co[:] for v in b.verts]); U=np.array([v[ly] for v in b.verts]); G=[[v.index for v in g.verts] for g in b.faces]; b.free(); return Q,G,U
def make(ob,arm,袖=((.16,.01,1.04),(.38,0,-.92))):
    """arm: 细分点的手臂参数 t（肩 0 肘 1，不在手臂上为 -1），返回 [(名,点,面,原点序号)]"""
    P,N,F,mi=grid(ob); x,y,z=P.T; yc=-.012; th=np.arctan2(x,-(y-yc)); r=np.hypot(x,y-yc); a=arm; isa=a>-.5
    tor=~isa&(z>.66)&(z<1.25); out=[]
    # 上衣
    neck=1.214+.36*(y+.045); keep=(((z>.750)&~isa&(z<neck+.022))|(isa&(a<.68)))&(z>.750)
    Q=P+N*.0075; base=np.maximum.reduce([radius(P,F,tor,q,th,yc) for q in(1.12,1.09,1.06)])
    fall=base+.005+.022*np.clip(1.10-z,0,.3)-.010*_s((1.06-z)/.08)*_s((z-.86)/.10); hip=np.maximum(radius(P,F,tor,.86,th,yc),radius(P,F,tor,.82,th,yc))+.008; k=_s((1.10-z)/.06)
    want=np.maximum(np.maximum(fall,r+.008),np.where(z<.97,hip,0)*_s((.97-z)/.10)); rr=np.where(tor,r+.0075+(want-r-.0075)*k,r)
    m=tor&(k>0); Q[m,0]=rr[m]*np.sin(th[m]); Q[m,1]=yc-rr[m]*np.cos(th[m])
    fl=np.where(isa,.006+.013*_s((a-.05)/.5),0); Q[isa]=(P+N*fl[:,None]+np.c_[np.zeros(len(P)),np.zeros(len(P)),-.010*_s((a-.1)/.5)*np.maximum(-N[:,2]+.3,0)])[isa]
    f=F[keep[F].all(1)]; out.append(('代衣_短袖',Q,f,22))
    # 短裤
    keep=(z<.95)&(z>.595)&~isa; Q=P+N*.004; t=np.clip((.84-z)/.22,0,1); side=np.sign(x); L=z<.745; cx=side*.060; cy=-.008
    dx=x-cx; dy=y-cy; rl=np.hypot(dx,dy); g=rl+.006+.020*t; Q[L]=np.stack([cx+dx/rl*g,cy+dy/rl*g,z],1)[L]; in_=L&(np.abs(Q[:,0])<.004); Q[in_,0]=side[in_]*.004
    U=~L; Q[U]=(P+N*(.004+.012*t)[:,None])[U]; f=F[keep[F].all(1)]; out.append(('代衣_短裤',Q,f,14)); R=[]
    for nm,Q,f,n in out:
        u,inv=np.unique(f,return_inverse=True); f=inv.reshape(-1,4); q=smooth(Q[u],f,n,.5)
        d=((q-P[u])*N[u]).sum(1); q=smooth(q+N[u]*np.maximum(.0035-d,0)[:,None],f,3,.4)
        if '短袖' in nm:
            c,m=np.array(袖[0]),np.array(袖[1]); pl=[((0,0,.800),(0,0,-1),None),((0,-.045,1.213),(0,-.34,1),None),(c,m,isa&(x>0)),(c*[-1,1,1],m*[-1,1,1],isa&(x<0))]
        else: pl=[((0,0,.612),(0,0,-1),None),((0,0,.935),(0,0,1),None)]
        R.append((nm,)+cut(q,f,u,pl))
    return P,F,mi,R
def add(nm,P,F,col):
    me=bpy.data.meshes.new(nm); me.from_pydata(P.tolist(),[],F if isinstance(F,list) else F.tolist()); me.polygons.foreach_set('use_smooth',np.ones(len(F),bool)); o=bpy.data.objects.new(nm,me); bpy.context.scene.collection.objects.link(o); m=o.modifiers.new('厚','SOLIDIFY'); m.thickness=.0022; m.offset=1; me.materials.append(col); return o
