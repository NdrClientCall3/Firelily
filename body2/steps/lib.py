# 每步公用：读写 blend、标记点、挤出、圈切、整圆、抓取笔刷、平滑笔刷、教程式截图（在 Blender 里跑）
import bpy,bmesh,numpy as np,math,json,os,sys
from mathutils import Matrix,Vector
MD='G:/Firelily_game/model3d/'; ST=MD+'body2/steps/'; TMP=MD+'body2/tmp_a/'
MATS=[('form',(.86,.86,.85,1)),('skin',(.85,.80,.77,1)),('nail',(.9,.7,.7,1))]
class Body:
    """半边网格 + 镜像。点名存在字符串层 'n' 里，按名字取点"""
    def __init__(s,src=None,ob='素体'):
        if src=='+': s.ob=bpy.data.objects.get(ob) or s._new(ob)                         # 同一文件里的另一个物体
        elif src: bpy.ops.wm.open_mainfile(filepath=ST+src+'.blend'); s.ob=bpy.data.objects[ob]
        else:
            bpy.ops.wm.read_factory_settings(use_empty=True); me=bpy.data.meshes.new('素体'); s.ob=bpy.data.objects.new('素体',me); bpy.context.scene.collection.objects.link(s.ob)
            for n,c in MATS: m=bpy.data.materials.new(n); m.diffuse_color=c; me.materials.append(m)
            m=s.ob.modifiers.new('镜像','MIRROR'); m.use_clip=True; m.merge_threshold=1e-6
        s.bm=bmesh.new(); s.bm.from_mesh(s.ob.data); s.L=s.bm.verts.layers.string.get('n') or s.bm.verts.layers.string.new('n')
    def _new(s,n):
        me=bpy.data.meshes.new(n); o=bpy.data.objects.new(n,me); bpy.context.scene.collection.objects.link(o)
        for k,_ in MATS: me.materials.append(bpy.data.materials[k])
        m=o.modifiers.new('镜像','MIRROR'); m.use_clip=True; m.merge_threshold=1e-6; return o
    def v(s,n):
        r=[v for v in s.bm.verts if v[s.L].decode()==n]; assert len(r)==1,(n,len(r)); return r[0]
    def vs(s,ns): return [s.v(n) for n in (ns.split() if isinstance(ns,str) else ns)]
    def name(s,v,n): v[s.L]=n.encode()
    def add(s,p,n): v=s.bm.verts.new(p); s.name(v,n); return v
    def face(s,ns): f=s.bm.faces.new(s.vs(ns)); f.smooth=False; return f
    def edge(s,a,b): return s.bm.edges.get((s.v(a),s.v(b)))
    def fc(s,ns): return s.bm.faces.get(s.vs(ns))
    def extrude_ring(s,old,new,closed=False):
        """整圈往外挤一段；新点先和旧点重合，之后再缩放移动"""
        o=s.vs(old); es=[s.bm.edges.get((a,b)) for a,b in zip(o,o[1:]+(o[:1] if closed else []))][:len(o) if closed else len(o)-1]
        r=bmesh.ops.extrude_edge_only(s.bm,edges=es); nv=[g for g in r['geom'] if isinstance(g,bmesh.types.BMVert)]; used=set()
        for a,n in zip(o,new.split()):
            b=min((q for q in nv if q not in used),key=lambda q:(q.co-a.co).length); assert (b.co-a.co).length<1e-7; used.add(b); s.name(b,n)
        return s.vs(new)
    def cut(s,edges,names,t=.5):
        """圈切：给出被切的一排边（按顺序），每条边中间加一点，再连成一圈"""
        E=[s.edge(a,b) for a,b in edges]; A=[s.v(a) for a,b in edges]; assert all(E),edges; new=[]
        for e,a,n,k in zip(E,A,names.split(),t if np.ndim(t) else [t]*len(E)): _,v=bmesh.utils.edge_split(e,a,k); s.name(v,n); new.append(v)
        for a,b in list(zip(new,new[1:]))+([(new[-1],new[0])] if len(new)>2 else []):
            f=[f for f in a.link_faces if b in f.verts]
            if f and not s.bm.edges.get((a,b)): bmesh.utils.face_split(f[0],a,b)
        return new
    def move(s,ns,d): 
        s.cen()
        for v in s.vs(ns): v.co+=Vector(d); s.clip(v)
    def clip(s,v):
        if v[s.L].decode() in s._c: v.co.x=0
    def cen(s): 
        s._c=getattr(s,'_c',set())|{v[s.L].decode() for v in s.bm.verts if abs(v.co.x)<1e-6}; return s._c
    def scale(s,ns,c,k):
        s.cen()
        for v in s.vs(ns): v.co=Vector([c[i]+(v.co[i]-c[i])*k[i] for i in range(3)]); s.clip(v)
    def ellipse(s,ns,c,ra,rb,a0,axes=(0,1),sgn=1,f=1.):
        """LoopTools 的 Circle：把这圈点等角排到椭圆上。axes 两个轴，a0 第一个点的角度（度）"""
        V=s.vs(ns); n=len(V)
        for i,v in enumerate(V):
            t=math.radians(a0+sgn*360*i/n); q=v.co.copy(); q[axes[0]]=c[0]+ra*math.cos(t); q[axes[1]]=c[1]+rb*math.sin(t); v.co=v.co.lerp(q,f)
    def flat(s,ns,ax,val):
        for v in s.vs(ns): v.co[ax]=val
    def grab(s,c,d,r,ign=None):
        """抓取笔刷：以 c 为中心、半径 r 内的点跟着 d 走，越远越少。ign 指定视线方向（0/1/2）时按画面上的距离算，等于透视选取整片拉"""
        s.cen(); c=np.array(c,float)
        for v in s.bm.verts:
            q=np.array(v.co)-c; 
            if ign is not None: q[ign]=0
            t=np.linalg.norm(q)/r
            if t<1: w=(1-t*t)**2; v.co+=Vector(np.array(d,float)*w); s.clip(v)
    def smooth(s,c,r,k=.5,it=1,lock=()):
        """平滑笔刷：往相邻点的平均位置靠；中线点镜像着算，开口边只沿开口走"""
        s.cen(); c=np.array(c,float); lock=set(lock.split() if isinstance(lock,str) else lock)
        for _ in range(it):
            N={}; C=s.cen()
            for v in s.bm.verts:
                t=np.linalg.norm(np.array(v.co)-c)/r; n=v[s.L].decode()
                if t>=1 or n in lock: continue
                es=[e for e in v.link_edges if e.is_boundary and n not in C] or list(v.link_edges); P=[np.array(e.other_vert(v).co) for e in es]
                if n in C: P+=[p*[-1,1,1] for p in P]
                N[v]=np.array(v.co)+(np.mean(P,0)-np.array(v.co))*k*(1-t*t)
            for v,p in N.items(): v.co=Vector(p); s.clip(v)
    def save(s,n):
        bmesh.ops.recalc_face_normals(s.bm,faces=s.bm.faces); s.bm.normal_update()
        if sum(f.calc_center_median().dot(f.normal)*f.calc_area() for f in s.bm.faces)<0: bmesh.ops.reverse_faces(s.bm,faces=s.bm.faces)      # 朝外
        s.check(); s.bm.to_mesh(s.ob.data); s.ob.data.update(); bpy.ops.wm.save_as_mainfile(filepath=ST+n+'.blend',compress=True)
        for v in s.bm.verts: assert v[s.L].decode(),('没命名',v.co)
        json.dump({v[s.L].decode():[round(c,5) for c in v.co] for v in s.bm.verts},open(TMP+n+'.json','w'))
        c=s.cen(); full=[(np.array(v.co)) for v in s.bm.verts]; np.savez(TMP+n+'.npz',P=np.array([[0 if v[s.L].decode() in c else v.co.x,v.co.y,v.co.z] for v in s.bm.verts]),F=np.array([[v.index for v in f.verts] for f in s.bm.faces],dtype=object if any(len(f.verts)!=4 for f in s.bm.faces) else int))
    def check(s):
        s.bm.verts.index_update(); q=[len(f.verts) for f in s.bm.faces]; print('CHK 半边面',len(q),'整体面',2*len(q),'非四边',[ [v[s.L].decode() for v in f.verts] for f in s.bm.faces if len(f.verts)!=4],'散点',sum(not v.link_faces for v in s.bm.verts),'三面共边',sum(len(e.link_faces)>2 for e in s.bm.edges))
# ------------------------------------------------- 截图 -------------------------------------------------
def shots(b,step,views,head=True,wire=True,sub=0):
    """views: {名: (yaw,pitch,中心xyz,宽m,高m,像素每米)}；背景透明，之后在 PIL 里垫底图"""
    sc=bpy.context.scene; r=sc.render; r.engine='BLENDER_WORKBENCH'; r.image_settings.file_format='PNG'; r.image_settings.color_mode='RGBA'; r.film_transparent=True; sc.view_settings.view_transform='Standard'; sc.display.render_aa='16'
    sh=sc.display.shading; sh.light='STUDIO'; sh.color_type='MATERIAL'; sh.show_specular_highlight=False; sh.show_cavity=False
    for v in list(sc.collection.objects):
        if v.name.startswith('tmp'): bpy.data.objects.remove(v)
    b.bm.verts.index_update(); P=np.array([v.co[:] for v in b.bm.verts]); F=[[v.index for v in f.verts] for f in b.bm.faces]; sys.path.insert(0,MD+'body2/tools'); import cc
    cen=[v.index for v in b.bm.verts if v[b.L].decode() in b.cen()]; idx,sg,G,mp=cc.mirror(len(P),F,cen); X=P[idx]; X[:,0]*=np.where(sg==0,0,sg)
    paths={e:[e[0],e[1]] for e in cc.edges_of(G)}; Gs=G
    for _ in range(sub):
        n=len(X); ek={e:i for i,e in enumerate(cc.edges_of(Gs))}
        for e,p in paths.items():
            q=[p[0]]
            for x,y in zip(p,p[1:]): q+=[n+ek[(min(x,y),max(x,y))],y]
            paths[e]=q
        X,Gs=cc.subdiv(Gs,X)
    def mesh(n,V,Fc,col,sm):
        me=bpy.data.meshes.new(n); me.from_pydata(V.tolist(),[],[list(map(int,f)) for f in Fc]); m=bpy.data.materials.new(n); m.diffuse_color=col; me.materials.append(m); me.polygons.foreach_set('use_smooth',np.full(len(Fc),sm)); o=bpy.data.objects.new(n,me); sc.collection.objects.link(o); return o
    made=[mesh('tmp身',X,Gs,(.62,.63,.64,1),sub>0)]; b.ob.hide_render=True
    if head: h=np.load(TMP+'head.npz'); made.append(mesh('tmp头',h['V'],h['F'],(.50,.51,.53,1),True))
    ppm=max(v[5] for v in views.values())
    if wire:
        cu=bpy.data.curves.new('tmp线','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.55/ppm*1.4; cu.bevel_resolution=0
        for p in paths.values(): q=X[p]; k=cu.splines.new('POLY'); k.points.add(len(q)-1); k.points.foreach_set('co',np.c_[q,np.ones(len(q))].ravel())
        m=bpy.data.materials.new('tmp线'); m.diffuse_color=(.02,.02,.02,1); cu.materials.append(m); o=bpy.data.objects.new('tmp线',cu); sc.collection.objects.link(o); made.append(o)
    for nm,(yaw,pit,c0,w,h,pp) in views.items():
        t,p=math.radians(yaw),math.radians(pit); back=np.array([math.sin(t)*math.cos(p),-math.cos(t)*math.cos(p),math.sin(p)]); right=np.array([math.cos(t),math.sin(t),0]); up=np.cross(back,right)
        c=bpy.data.cameras.new('tmpc'); o=bpy.data.objects.new('tmpc',c); sc.collection.objects.link(o); c.type='ORTHO'; c.ortho_scale=max(w,h); c.clip_start=.01; c.clip_end=30; pos=np.array(c0)+back*5
        o.matrix_world=Matrix([[right[i],up[i],back[i],pos[i]] for i in range(3)]+[[0,0,0,1]]); sc.camera=o; r.resolution_x=round(w*pp); r.resolution_y=round(h*pp); r.resolution_percentage=100; r.filepath=TMP+step+'_'+nm+'.png'; bpy.ops.render.render(write_still=True)
    vf=TMP+step+'_views.json'; old=json.load(open(vf)) if os.path.exists(vf) else {}; old.update({k:[float(x) if not isinstance(x,(tuple,list)) else list(map(float,x)) for x in v] for k,v in views.items()}); json.dump(old,open(vf,'w'))
def report(b,rings,tag=''):
    """每圈和底图的差（毫米，正=比底图大）：外侧、前、后"""
    d=np.load(TMP+'prof.npz'); I=lambda k,z:float(np.interp(z,d['z'],d[k]))
    for r in rings:
        V=[np.array(v.co) for v in b.vs(r)]; x=max(V,key=lambda p:p[0]); f=min(V,key=lambda p:p[1]); k=max(V,key=lambda p:p[1]); print('INFO',tag,'z%.3f 外%+.1f 前%+.1f 后%+.1f'%(x[2],(x[0]-I('o',x[2]))*1e3,(I('f',f[2])-f[1])*1e3,(k[1]-I('b',k[2]))*1e3))
COL='0 1 A 2 3 4 B 5 6'.split()
