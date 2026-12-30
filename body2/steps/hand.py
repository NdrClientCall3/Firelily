# 手部公用：细分、转弯切刀、关节转、整圈成形、截图（在 Blender 里跑）
from lib import *
sys.path.insert(0,MD+'body2/tools'); import cc
A8=lambda p:' '.join(p+str(i) for i in range(1,9))                        # 一圈 8 点：1 顶(+Z) 2 3前(-Y) 4 5底 6 7后 8
def vv(p): return np.array(p,float)
COLS=[(.62,.63,.64,1),(.62,.63,.64,1),(.80,.52,.50,1)]
class Hand(Body):
    def ring(s,ns,c,w,h,tilt=0,yaw=0,roll=0,sq=0.):
        """整圆后缩放、转到位：c 中心，w 横宽 h 上下厚（米），tilt 往下弯的角度，yaw 往小指侧转，sq 往方里推"""
        V=s.vs(ns); n=len(V); t,y,r=[math.radians(a) for a in(tilt,yaw,roll)]
        R=Matrix.Rotation(y,3,'Z')@Matrix.Rotation(t,3,'Y')@Matrix.Rotation(r,3,'X')
        for i,v in enumerate(V):
            a=2*math.pi*i/n; k=1+sq*(1-abs(math.cos(2*a))) ; v.co=Vector(c)+R@Vector((0,-w/2*math.sin(a)*k,h/2*math.cos(a)*k))
    def rot(s,vs,piv,axis,deg):
        M=Matrix.Rotation(math.radians(deg),3,Vector(axis)); piv=Vector(piv)
        for v in vs: v.co=piv+M@(v.co-piv)
    def names(s,pre): return [v for v in s.bm.verts if v[s.L].decode().startswith(pre)]
    def subsurf(s,namer):
        """细分一档并应用（Subdivision 1 → Apply）"""
        s.bm.verts.index_update(); X=np.array([v.co[:] for v in s.bm.verts]); F=[[v.index for v in f.verts] for f in s.bm.faces]; X,G=cc.subdiv(F,X); s.bm.clear(); s.L=s.bm.verts.layers.string.get('n') or s.bm.verts.layers.string.new('n')
        V=[s.bm.verts.new(p) for p in X]
        for g in G: s.bm.faces.new([V[i] for i in g])
        for v in V: s.name(v,namer(np.array(v.co)))
    def knife(s,path,names,t=.5):
        """切刀：依次穿过 path 里的边。对边直穿；邻边是转弯，在面里加一个中心点拆成三个四边面"""
        E=[s.edge(a,b) for a,b in path]; assert all(E),[p for p,e in zip(path,E) if not e]; ns=names.split(); M=[]; fl=[]
        for e,g in zip(E,E[1:]): f=[f for f in e.link_faces if g in f.edges]; assert len(f)==1,(path,len(f)); fl.append([v for v in f[0].verts]); 
        fo=[[f for f in e.link_faces if g in f.edges][0] for e,g in zip(E,E[1:])]; A=[s.v(a) for a,b in path]; corner=[not (set(e.verts).isdisjoint(g.verts)) for e,g in zip(E,E[1:])]; far=[]
        for q,e,g,c in zip(fl,E,E[1:],corner): far.append([v for v in q if v not in e.verts and v not in g.verts][0] if c else None)
        for e,a,n in zip(E,A,ns): _,v=bmesh.utils.edge_split(e,a,t); s.name(v,n); M.append(v)
        for i,(f,c) in enumerate(zip(fo,corner)):
            a,b=M[i],M[i+1]
            if not c: bmesh.utils.face_split(f,a,b)
            else:
                loop=[v for v in f.verts]; mi=f.material_index; o=s.bm.verts.new((a.co+b.co)/2*.5+sum((v.co for v in fl[i]),Vector())/4*.5); s.name(o,ns[len(M)+sum(corner[:i])]); k=loop.index(a); loop=loop[k:]+loop[:k]; j=loop.index(b); h=loop.index(far[i]); s.bm.faces.remove(f)
                P=[(0,j),(j,h),(h,len(loop))] if j<h else [(0,h),(h,j),(j,len(loop))]
                for x,y in P: g=s.bm.faces.new([loop[q%len(loop)] for q in range(x,y+1)]+[o]); g.material_index=mi
        return M
    def joinfrom(s,o):
        """Ctrl+J：把另一个物体的网格并进来"""
        m={v:s.add(v.co,v[o.L].decode()) for v in o.bm.verts}
        for f in o.bm.faces: g=s.bm.faces.new([m[v] for v in f.verts]); g.material_index=f.material_index
    def merge(s,a,b,n,k=.5):
        """两点并到中间"""
        A,B=s.v(a),s.v(b); p=A.co.lerp(B.co,k); bmesh.ops.weld_verts(s.bm,targetmap={B:A}); A.co=p; s.name(A,n)
def saveall(n,obs):
    for o in obs[1:]:
        bmesh.ops.recalc_face_normals(o.bm,faces=o.bm.faces); o.check(); o.bm.to_mesh(o.ob.data); o.ob.data.update()
        o.bm.verts.index_update(); np.savez(TMP+n+'_'+o.ob.name+'.npz',P=np.array([v.co[:] for v in o.bm.verts]),F=np.array([[v.index for v in f.verts] for f in o.bm.faces],dtype=object),m=np.array([f.material_index for f in o.bm.faces]),n=np.array([v[o.L].decode() for v in o.bm.verts]))
    obs[0].save(n)
def shotsH(step,obs,views,sub=0,wire=True,arm=True,mir=False,lw=1.):
    """obs[0] 是身体（只当背景的手臂），其余是手的物体；只出她的左手"""
    sc=bpy.context.scene; r=sc.render; r.engine='BLENDER_WORKBENCH'; r.image_settings.file_format='PNG'; r.image_settings.color_mode='RGBA'; r.film_transparent=True; sc.view_settings.view_transform='Standard'; sc.display.render_aa='16'; sh=sc.display.shading; sh.light='STUDIO'; sh.color_type='MATERIAL'; sh.show_specular_highlight=False; sh.show_cavity=sub>0 and not wire
    if sh.show_cavity: sh.cavity_type='BOTH'; sh.cavity_ridge_factor=.4; sh.cavity_valley_factor=1.
    for o in list(sc.collection.objects):
        if o.name.startswith('tmp'): bpy.data.objects.remove(o)
        else: o.hide_render=not o.name.startswith('keep')
    ppm=max(v[5] for v in views.values()); cols=COLS
    for i,b in enumerate(obs):
        if i==0 and not arm: continue
        b.bm.verts.index_update(); X=np.array([v.co[:] for v in b.bm.verts]); G=[[v.index for v in f.verts] for f in b.bm.faces]; mi=[f.material_index for f in b.bm.faces]
        if i==0: cen=[v.index for v in b.bm.verts if v[b.L].decode() in b.cen()]; idx,sg,G,mp=cc.mirror(len(X),G,cen); X=X[idx]; X[:,0]*=np.where(sg==0,0,sg); mi=mi+mi
        if not G: continue
        paths={e:[e[0],e[1]] for e in cc.edges_of(G)}
        for _ in range(sub):
            n=len(X); ek={e:j for j,e in enumerate(cc.edges_of(G))}; k=[len(f) for f in G]
            for e,p in paths.items():
                q=[p[0]]
                for x,y in zip(p,p[1:]): q+=[n+ek[(min(x,y),max(x,y))],y]
                paths[e]=q
            mi=[m for m,c in zip(mi,k) for _i in range(c)]; X,G=cc.subdiv(G,X)
        me=bpy.data.meshes.new('tmp'); me.from_pydata(X.tolist(),[],[list(map(int,f)) for f in G])
        for c in cols: m=bpy.data.materials.new('tmp'); m.diffuse_color=c; me.materials.append(m)
        me.polygons.foreach_set('material_index',np.array(mi,np.int32)); me.polygons.foreach_set('use_smooth',np.full(len(G),sub>0)); sc.collection.objects.link(bpy.data.objects.new('tmp',me))
        if wire:
            cu=bpy.data.curves.new('tmp','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.75/ppm*lw
            for p in paths.values(): q=X[p]; k=cu.splines.new('POLY'); k.points.add(len(q)-1); k.points.foreach_set('co',np.c_[q,np.ones(len(q))].ravel())
            m=bpy.data.materials.new('tmp'); m.diffuse_color=(.02,.02,.02,1); cu.materials.append(m); sc.collection.objects.link(bpy.data.objects.new('tmp',cu))
    vf=TMP+step+'_views.json'; old=json.load(open(vf)) if os.path.exists(vf) else {}
    for nm,(yaw,pit,c0,w,h,pp) in views.items():
        t,p=math.radians(yaw),math.radians(pit); back=np.array([math.sin(t)*math.cos(p),-math.cos(t)*math.cos(p),math.sin(p)]); right=np.array([math.cos(t),math.sin(t),0]); up=np.cross(back,right)
        c=bpy.data.cameras.new('tmpc'); o=bpy.data.objects.new('tmpc',c); sc.collection.objects.link(o); c.type='ORTHO'; c.ortho_scale=max(w,h); c.clip_start=.01; c.clip_end=30; pos=np.array(c0)+back*2
        o.matrix_world=Matrix([[right[i],up[i],back[i],pos[i]] for i in range(3)]+[[0,0,0,1]]); sc.camera=o; r.resolution_x=round(w*pp); r.resolution_y=round(h*pp); r.resolution_percentage=100; r.filepath=TMP+step+'_'+nm+'.png'; bpy.ops.render.render(write_still=True); old[nm]=[yaw,pit,list(map(float,c0)),w,h,pp]
    json.dump(old,open(vf,'w'))
def top(cx,cy,w,pp): return (0,90,(cx,cy,1.18),w,w*.6,pp)
def front(cx,cz,w,pp): return (0,0,(cx,0,cz),w,w*.6,pp)
