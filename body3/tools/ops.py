# 建模操作（右半边 x>=0，单位毫米）：挤出、切圈、整圆、桥接、抓取、平滑；全部对应教程里的按键
import bpy,bmesh,math,os,sys,json,numpy as np
from mathutils import Vector,Matrix
R3='G:/Firelily_game/model3d/body3/'
class M:
    def __init__(s): s.bm=bmesh.new(); s.n={}; s.bl=s.bm.verts.layers.float.new('_BL'); s.sb=s.bm.verts.layers.float.new('_SB')                       # n: 名字 -> 点
    # ---- 编辑模式
    def add(s,name,p): v=s.bm.verts.new(p); s.n[name]=v; return v
    def face(s,*names): return s.bm.faces.new([s.n[a] if isinstance(a,str) else a for a in names])
    def g(s,**kw):                                                     # G：把点挪到
        for k,p in kw.items(): s.n[k].co=Vector(p)
    def extrude(s,old,new,d=(0,0,0),closed=False,flip=False):           # E
        V=[s.add(b,s.n[a].co+Vector(d)) for a,b in zip(old,new)]; k=len(old)
        for i in range(k if closed else k-1):
            j=(i+1)%k; q=[s.n[old[i]],V[i],V[j],s.n[old[j]]]
            s.bm.faces.new(q[::-1] if flip else q)
        return V
    def cut(s,a,b,nm,t=.5):                                            # Ctrl+R：过 a-b 这条边的整圈，nm(名1,名2)->新名
        E0=s.bm.edges.get([s.n[a],s.n[b]]); inv={v:k for k,v in s.n.items()}; ring=[(E0,s.n[a])]; faces=[]; closed=False
        def step(f,e,va):                                              # 四边面对边；返回 (对边, 和 va 同侧的点)
            l=[l for l in f.loops if l.edge==e][0]; o=l.link_loop_next.link_loop_next.edge
            x=[g for g in va.link_edges if g!=e and g in f.edges][0]; return o,x.other_vert(va)
        for side,f in enumerate(list(E0.link_faces)):
            if closed: break
            e,va=E0,s.n[a]
            while f and len(f.verts)==4 and f not in faces:
                faces.append(f); o,w=step(f,e,va)
                if o==E0: closed=True; break
                ring.insert(0,(o,w)) if side else ring.append((o,w))
                e,va=o,w; nx=[x for x in o.link_faces if x!=f]; f=nx[0] if nx else None
        info=[(e,va,e.other_vert(va)) for e,va in ring]; mid={}
        for e,va,vb in info:
            p=va.co.lerp(vb.co,t); _,v=bmesh.utils.edge_split(e,va,t); v.co=p; mid[(va,vb)]=v
            s.n[nm(inv.get(va,'?'),inv.get(vb,'?'))]=v
        ms=set(mid.values())
        for f in faces:
            w=[v for v in f.verts if v in ms]
            bmesh.utils.face_split(f,w[0],w[1])
        return list(mid.values())
    def dissolve(s,names):
        V={s.n[x] for x in names}; E=[e for e in s.bm.edges if e.verts[0] in V and e.verts[1] in V]
        bmesh.ops.dissolve_edges(s.bm,edges=E,use_verts=True)
        for x in names: s.n.pop(x)
    # ---- 雕刻模式
    def grab(s,p,d,r,front=None,only=None):                             # 抓取：在 p 处按下，拖 d，半径 r；front=视线方向时只动朝着你的那一面
        p=Vector(p); d=Vector(d); s.bm.normal_update()
        for v in s.bm.verts:
            q=(v.co-p).length/r
            if q<1 and (only is None or only(v.co)):
                w=1-q; w=w*w*(3-2*w)
                if front is not None: w*=max(0,min(1,v.normal.dot(Vector(front))*2+.4))
                x0=v.co.x; v.co+=d*w
                if abs(x0)<1e-4: v.co.x=0
                elif v.co.x<.5: v.co.x=.5
    def smooth(s,p,r,k=.5,it=1,only=None,keep=()):                       # Shift+抓：平滑
        p=Vector(p); K={s.n[x] for x in keep if x in s.n}
        for _ in range(it):
            N={}
            for v in s.bm.verts:
                q=(v.co-p).length/r
                if q>=1 or v in K or (only and not only(v.co)): continue
                L=[e.other_vert(v) for e in v.link_edges if (not v.is_boundary) or (e.is_boundary)]
                c=[o.co.copy() for o in L]
                if abs(v.co.x)<1e-4 and not False:
                    nb=[e.other_vert(v) for e in v.link_edges]; mid=[o.co.copy() for o in nb if abs(o.co.x)<1e-4]; sd=[o.co.copy() for o in nb if abs(o.co.x)>=1e-4]
                    c=mid+sd+[Vector((-x.x,x.y,x.z)) for x in sd]
                elif v.is_boundary and v.co.x>1: continue
                w=1-q; w=w*w*(3-2*w)
                if c: N[v]=v.co.lerp(sum(c,Vector())/len(c),w*k)
            for v,c in N.items():
                x0=v.co.x; v.co=c
                if abs(x0)<1e-4: v.co.x=0
    def subdiv(s,it=1):                                                 # 应用细分（和修改器同一算法）
        import cc
        s.bm.verts.index_update(); P=np.array([v.co[:] for v in s.bm.verts]); F=[[v.index for v in f.verts] for f in s.bm.faces]
        cen=[i for i in range(len(P)) if abs(P[i,0])<1e-4]
        for _ in range(it):
            idx,sg,G,mp=cc.mirror(len(P),F,cen); X=P[idx]; X[:,0]*=np.where(sg==0,0,sg); X,G=cc.subdiv(G,X)
            keep=X[:,0]>-1e-6; m=np.cumsum(keep)-1; F=[[int(m[i]) for i in f] for f in G if all(keep[i] for i in f)]; P=X[keep]; P[np.abs(P[:,0])<1e-6,0]=0; cen=[i for i in range(len(P)) if P[i,0]==0]
        s.bm.free(); s.bm=bmesh.new(); s.bl=s.bm.verts.layers.float.new('_BL'); s.sb=s.bm.verts.layers.float.new('_SB'); V=[s.bm.verts.new(p) for p in P]
        for v in V: v[s.sb]=.5
        [s.bm.faces.new([V[i] for i in f]) for f in F]; s.n={}; return s
    def fix(s):                                                         # Shift+N 统一朝外
        bmesh.ops.recalc_face_normals(s.bm,faces=s.bm.faces); s.bm.normal_update(); c=sum((f.calc_center_median() for f in s.bm.faces),Vector())/len(s.bm.faces); c.x=0
        if sum((f.calc_center_median()-c).dot(f.normal)*f.calc_area() for f in s.bm.faces)<0: bmesh.ops.reverse_faces(s.bm,faces=s.bm.faces)
    def data(s):
        s.fix()
        s.bm.verts.index_update(); return np.array([v.co[:] for v in s.bm.verts]),[[v.index for v in f.verts] for f in s.bm.faces]
    def save(s,path):
        P,F=s.data(); inv={v.index:k for k,v in s.n.items()}
        json.dump({'P':P.round(4).tolist(),'F':F,'mat':[f.material_index for f in s.bm.faces],'BL':[round(v[s.bl],4) for v in s.bm.verts],'SB':[round(v[s.sb],4) for v in s.bm.verts],'n':{k:v.index for k,v in s.n.items()}},open(path,'w'))
    def load(path):
        d=json.load(open(path)); s=M(); V=[s.bm.verts.new(p) for p in d['P']]
        for v,x,y in zip(V,d.get('BL') or [0]*len(V),d.get('SB') or [.5]*len(V)): v[s.bl]=x; v[s.sb]=y
        for f,q in zip(d['F'],d.get('mat') or [0]*len(d['F'])): s.bm.faces.new([V[i] for i in f]).material_index=q
        s.n={k:V[i] for k,i in d['n'].items()}; s.bm.verts.ensure_lookup_table(); return s
    def check(s):
        s.fix(); q=[len(f.verts) for f in s.bm.faces]; nm=[e for e in s.bm.edges if not e.is_manifold and not e.is_boundary]
        fl=[e for e in s.bm.edges if len(e.link_faces)==2 and not e.is_contiguous]
        return f'点{len(s.bm.verts)} 面{len(q)} 非四边{sum(x!=4 for x in q)} 非流形{len(nm)} 反面{len(fl)}'
# ---------- 出图：教程同款视角（粉色底图垫在后面）
VIEW={'正':(0,0),'侧':(90,0),'背':(180,0),'俯':(0,90),'仰':(0,-90),'半侧':(35,0),'背半侧':(145,0),'左侧':(-90,0)}
def _mat(n,c):
    m=bpy.data.materials.get(n) or bpy.data.materials.new(n); m.diffuse_color=(*c,1); return m
def show(m,shots,out,sub=0,head=True,ref=True,wire=True,cols=None,W=640,H=560,bg=(.235,.235,.24),light=None,color=(.62,.63,.63),smooth=None,extra=None,lw=.55):
    """shots: [(视角 或 (yaw,pitch), 中心xyz毫米, 视野宽毫米, 标题)]"""
    import cc; out=os.path.abspath(out)
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.world=bpy.data.worlds.new('w')
    def mk(n,P,F,mat,sm=False):
        me=bpy.data.meshes.new(n); me.from_pydata((np.asarray(P)/1000).tolist(),[],F); me.update(); me.materials.append(mat)
        if sm: me.polygons.foreach_set('use_smooth',np.ones(len(F),bool))
        o=bpy.data.objects.new(n,me); sc.collection.objects.link(o); return o
    P,F=m.data() if isinstance(m,M) else m
    cen=[i for i in range(len(P)) if abs(P[i,0])<1e-4]; idx,sg,G,mp=cc.mirror(len(P),F,cen); X=P[idx].copy(); X[:,0]*=np.where(sg==0,0,sg)
    X0,G0=X,G; paths={e:[e[0],e[1]] for e in cc.edges_of(G)}
    for _ in range(sub):
        n=len(X); ek={e:i for i,e in enumerate(cc.edges_of(G))}
        for e,p in paths.items():
            q=[p[0]]
            for a,b in zip(p,p[1:]): q+=[n+ek[(min(a,b),max(a,b))],b]
            paths[e]=q
        X,G=cc.subdiv(G,X)
    mk('body',X,G,_mat('b',color),sub>0 if smooth is None else smooth)
    if wire:
        cu=bpy.data.curves.new('c','CURVE'); cu.dimensions='3D'; cu.bevel_depth=lw/1000; cu.bevel_resolution=0
        for p in paths.values(): sp=cu.splines.new('POLY'); sp.points.add(len(p)-1); sp.points.foreach_set('co',np.c_[X[p]/1000,np.ones(len(p))].ravel())
        cu.materials.append(_mat('l',(.02,.02,.02))); o=bpy.data.objects.new('c',cu); sc.collection.objects.link(o)
    if head:
        d=json.load(open(R3+'底图/头_低面.json')); hp=np.array(d['P'])*1000; N=len(hp); mk('head',np.r_[hp,hp*[-1,1,1]],d['F']+[[i+N for i in f[::-1]] for f in d['F']],_mat('h',(.55,.55,.56)),True)
    RF={}
    if ref:
        d=np.load(R3+'底图/轮廓.npz'); pk=_mat('p',(.92,.38,.32))
        Q=np.r_[d['front_out'],d['front_in'],d['front_side'][1:],d['front_inn'],[[0,1285]]]; S=np.r_[d['side_f'],d['side_b']]
        q=np.r_[np.c_[Q[:,0],np.full(len(Q),900.),Q[:,1]]]; n=len(q); RF['正']=[mk('rf',np.r_[q,q*[-1,1,1]],[list(range(n)),list(range(n,2*n))],pk)]; RF['背']=[mk('rb',np.r_[q,q*[-1,1,1]]*[1,-1,1],[list(range(n)),list(range(n,2*n))],pk)]
        RF['侧']=[mk('rs',np.c_[np.full(len(S),-1500.),S],[list(range(len(S)))],pk)]
    if extra: extra(sc,mk,_mat)
    r=sc.render; r.engine='BLENDER_WORKBENCH'; r.image_settings.file_format='PNG'; r.film_transparent=False; sc.view_settings.view_transform='Standard'; sc.display.render_aa='8'
    sh=sc.display.shading; sh.light='STUDIO'; sh.color_type='MATERIAL'; sh.background_type='VIEWPORT'; sh.background_color=bg; sh.show_specular_highlight=False; sh.show_cavity=False
    if light=='侧':
        sh.light='STUDIO'; sh.show_shadows=False
    if light=='黑': sh.light='FLAT'
    if light=='侧': sh.light='FLAT'; sh.color_type='VERTEX'
    r.resolution_x=W; r.resolution_y=H; files=[]
    for k,(v,c,w,*t) in enumerate(shots):
        yaw,pit=VIEW[v] if isinstance(v,str) else v
        for a,l in RF.items():
            for o in l: o.hide_render=(a!=v)
        y,p=math.radians(yaw),math.radians(pit); back=np.array([math.sin(y)*math.cos(p),-math.cos(y)*math.cos(p),math.sin(p)]); right=np.array([math.cos(y),math.sin(y),0]); up=np.cross(back,right)
        if light=='侧':
            L=right*-.72+up*.52+back*.46; L/=np.linalg.norm(L)
            for ob in [o for o in sc.objects if o.type=='MESH']:
                me=ob.data; N=np.empty(len(me.vertices)*3); me.vertex_normals.foreach_get('vector',N); N=N.reshape(-1,3); l=N@L; b0=np.array(me.materials[0].diffuse_color[:3])
                t=np.clip(l*.5+.5,0,1)**1.7; cl=b0*(.05+.98*t)[:,None]; a=me.color_attributes.get('L') or me.color_attributes.new('L','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.c_[cl,np.ones(len(cl))].ravel()); me.color_attributes.active_color=a; me.attributes.render_color_index=0
        cam=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',cam); sc.collection.objects.link(o); cam.type='ORTHO'; cam.ortho_scale=w/1000*max(1,H/W); cam.clip_end=30; cam.sensor_fit='AUTO'
        pos=np.array(c)/1000+back*5; o.matrix_world=Matrix([[right[i],up[i],back[i],pos[i]] for i in range(3)]+[[0,0,0,1]]); sc.camera=o
        f=f'{out}_{k}.png'; r.filepath=f; bpy.ops.render.render(write_still=True); files.append(f)
    import img
    I=[img.load(f) for f in files]; C=cols or len(I); rows=[I[i:i+C] for i in range(0,len(I),C)]
    for q in rows:
        while len(q)<C: q.append(np.full_like(I[0],.24))
    img.save(out+'.png',np.concatenate([np.concatenate(q,1) for q in rows],0)); [os.remove(f) for f in files]
