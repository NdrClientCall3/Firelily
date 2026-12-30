import bpy,sys,os,math,numpy as np
from mathutils import Vector,Matrix
R='G:/Firelily_game/model3d/clothes/'; import os; BD=R+os.environ.get('BD','tmp')+'/'      # 素体数据目录
def args(): return sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def clear(): bpy.ops.wm.read_factory_settings(use_empty=True)
def mesh(name,P,F,E=(),smooth=True,col=(.62,.62,.63,1),coll=None):
    m=bpy.data.meshes.new(name); m.from_pydata([tuple(map(float,p)) for p in P],[tuple(map(int,e)) for e in E],[tuple(int(i) for i in f if i>=0) for f in F]); m.update()
    if smooth: m.polygons.foreach_set('use_smooth',[True]*len(m.polygons))
    o=bpy.data.objects.new(name,m); (coll or bpy.context.scene.collection).objects.link(o); o.color=col; return o
def body(hide=(1,),name='素体'):
    d=np.load(BD+'body.npz'); F=d['f']; h=np.isin(d['part'],hide)
    F=F[~h[F].any(1)] if len(hide) else F
    return mesh(name,d['v'],F,col=(.5,.48,.47,1))
def ctx(which=('ctx_hair',)):
    for k in which:
        d=np.load(R+'tmp/'+k+'.npz'); mesh(k,d['P'],d['F'],col=(.5,.48,.47,1))
def P_of(o,ev=True):
    if ev: o=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    m=o.data; v=np.empty(len(m.vertices)*3); m.vertices.foreach_get('co',v); return v.reshape(-1,3)
def clay(c=(.55,.55,.55),name='clay'):
    k=name+str(c); m=bpy.data.materials.get(k)
    if m: return m
    m=bpy.data.materials.new(k); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=.62; b.inputs['Specular IOR Level'].default_value=.25; return m
def setup():
    """柔光灰模：三盏平行光跟镜头，光向和 S_四视图 接近（左上前方）"""
    sc=bpy.context.scene; sc.render.engine='BLENDER_EEVEE_NEXT'; sc.eevee.taa_render_samples=24; sc.render.image_settings.file_format='PNG'; sc.render.film_transparent=False
    sc.view_settings.view_transform='Standard'; w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.5,.5,.5,1)
    sc.eevee.use_shadows=True; sc.eevee.use_fast_gi=True; sc.eevee.use_raytracing=True; sc.eevee.fast_gi_distance=.12; sc.eevee.fast_gi_method='AMBIENT_OCCLUSION_ONLY' if 'AMBIENT_OCCLUSION_ONLY' in [e.identifier for e in sc.eevee.bl_rna.properties['fast_gi_method'].enum_items] else sc.eevee.fast_gi_method
    for n,e,an in (('key',1.55,.12),('fill',.3,.5),('rim',.5,.3)):
        l=bpy.data.lights.new(n,'SUN'); l.energy=e; l.angle=an; l.use_shadow=(n=='key'); o=bpy.data.objects.new(n,l); sc.collection.objects.link(o)
    for o in bpy.data.objects:
        if o.type in('MESH','CURVE') and not o.data.materials: o.data.materials.append(clay(tuple(round(c,3) for c in o.color[:3])))
TOONLIGHT=False
LD={'key':(-.75,.95,1),'fill':(.9,.1,.8),'rim':(.6,.8,-.9)}
def cam(az=0,el=0,c=(0,-.03,.79),h=1.707,W=400,H=860,out='x.png'):
    """az：镜头绕着她转，0 正面，90 看她左侧，180 背面；h 画面高度（米）"""
    if any(q.type=='MESH' and not q.hide_render and q.name.startswith(('素体','露出','身体')) for q in bpy.data.objects): el=max(el,0)      # 穿在身上的图一律不从下往上看；查裙摆结构用 look_sk.sh，只渲染裙子
    sc=bpy.context.scene; o=sc.camera
    if not o:
        o=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); sc.collection.objects.link(o); sc.camera=o
    a,e=math.radians(az),math.radians(el); d=Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))
    o.location=Vector(c)+d*5; o.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); 
    B=o.rotation_euler.to_matrix()
    if TOONLIGHT: B=(-Vector((math.sin(a),-math.cos(a),0))).to_track_quat('-Z','Y').to_matrix()      # 上色图的灯只跟水平方位走，俯视时不变
    for m_ in bpy.data.materials:
        if m_.use_nodes and 'LDIR' in m_.node_tree.nodes: q_=(B@Vector(LD['key'])).normalized(); [setattr(m_.node_tree.nodes['LDIR'].inputs[k],'default_value',q_[k]) for k in range(3)]
    for n,v in LD.items(): bpy.data.objects[n].rotation_euler=(-(B@Vector(v))).to_track_quat('-Z','Y').to_euler()
    cd=o.data; cd.type='ORTHO'; cd.clip_end=20
    cd.ortho_scale=h*max(W,H)/H; cd.sensor_fit='AUTO'; sc.render.resolution_x=W; sc.render.resolution_y=H; sc.render.filepath=os.path.abspath(out) if not os.path.isabs(out) else out
    bpy.ops.render.render(write_still=True)
def wireobj(o,r=.0004,col=(.05,.05,.05,1),lift=0):
    """把网格的边渲成细线（含没有面的缝合边）"""
    m=o.data; P=P_of(o,False); c=bpy.data.curves.new(o.name+'线','CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=0
    for e in m.edges:
        s=c.splines.new('POLY'); s.points.add(1); s.points[0].co=(*P[e.vertices[0]],1); s.points[1].co=(*P[e.vertices[1]],1)
    q=bpy.data.objects.new(o.name+'线',c); bpy.context.scene.collection.objects.link(q); q.color=col; return q
def tree(o):
    from mathutils.bvhtree import BVHTree
    return BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get())
def sdist(T,Q):
    D=np.empty(len(Q)); N=np.empty((len(Q),3))
    for i,q in enumerate(Q):
        q=Vector(q); c,n,_,d=T.find_nearest(q); s=1 if (q-c).dot(n)>0 else -1; D[i]=s*d; N[i]=n if d<1e-6 else (q-c)/d*s
    return D,N
def pushout(T,W,IDs,gap,it=12,k=.5,keep=(),sew=None,edge=True):
    """起始位置推到身体外 gap 处，片内平滑，免得一开始就穿"""
    W=W.copy(); W0=W.copy()
    for a in range(it):
        for I in IDs:
            G=W[I]; L=G.copy(); L[1:-1,1:-1]=.25*(G[2:,1:-1]+G[:-2,1:-1]+G[1:-1,2:]+G[1:-1,:-2])
            for e in((0,-1) if edge else ()): L[e,1:-1]=.5*(G[e,2:]+G[e,:-2]); L[1:-1,e]=.5*(G[2:,e]+G[:-2,e])
            W[I]=G+(L-G)*k
        if sew is not None:
            for _ in range(4): c=.5*(W[sew[:,0]]+W[sew[:,1]]); W[sew[:,0]]=c; W[sew[:,1]]=c
        D,N=sdist(T,W); m=D<gap; W[m]+=N[m]*(gap-D[m])[:,None]
        if len(keep): W[keep]=W0[keep]
    return W
def frontsurf(T):
    def f(x,z):
        h=T.ray_cast(Vector((float(x),-.5,float(z))),Vector((0,1,0))); return h[0].y if h[0] else None
    return f
def restclip(o,W,pin,n):
    """布的静止长度取第 1 帧（平片）；第 1 到 n 帧整片钉着搬到起始摆位 W，之后只留 pin 钉住"""
    o.shape_key_add(name='平片'); k=o.shape_key_add(name='摆位'); k.data.foreach_set('co',np.asarray(W,float).ravel())
    for f,v in((1,0),(n-2,1)): k.value=v; k.keyframe_insert('value',frame=f)
    g=o.vertex_groups.new(name='钉'); g.add(list(range(len(o.data.vertices))),0,'REPLACE')
    if len(pin): g.add([int(i) for i in pin],1,'REPLACE')
    m=o.modifiers.new('整片钉住','VERTEX_WEIGHT_MIX'); m.vertex_group_a='钉'; m.default_weight_b=1; m.mix_set='ALL'; m.mix_mode='ADD'
    for f,v in((1,1),(n,1),(n+1,0)): m.mask_constant=v; m.keyframe_insert('mask_constant',frame=f)
def merge_map(S,n):
    par=np.arange(n)
    def fd(i):
        while par[i]!=i: i=par[i]
        return i
    for i,j in S: a,b=fd(i),fd(j); par[max(a,b)]=min(a,b)
    return np.array([fd(i) for i in range(n)])
def isorelax(T,W,V,F,S,pin,gap,it=1500,every=15,smooth=.02,grav=0,merged=False):
    """摆位微调：缝口当成一点，把每条边拉回平片长度，同时不进身体。只为模拟开头不弹跳"""
    n=len(W); rt=merge_map(S,n); cnt=np.bincount(rt,minlength=n); av=lambda X:np.stack([np.bincount(rt,X[:,k],n) for k in range(3)],1)/np.maximum(cnt,1)[:,None]
    E=np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,3]],F[:,[3,0]],F[:,[0,2]],F[:,[1,3]]]; L=np.linalg.norm(V[E[:,0]]-V[E[:,1]],axis=1); w=np.r_[np.ones(4*len(F)),np.full(2*len(F),.4)]; A,B=rt[E[:,0]],rt[E[:,1]]
    X=av(W); P0=X.copy(); fx=np.unique(rt[pin]); u=np.unique(rt); deg=np.bincount(A,w,n)+np.bincount(B,w,n); deg=np.maximum(deg,1)
    for k in range(it):
        d=X[B]-X[A]; l=np.linalg.norm(d,axis=1)+1e-9; c=d*((l-L)/l*w*.5)[:,None]; D=np.stack([np.bincount(A,c[:,j],n)-np.bincount(B,c[:,j],n) for j in range(3)],1)/deg[:,None]
        X=X+D*1.6; X[u,2]-=grav
        if smooth:                                     # 抗弯：双拉普拉斯，只压小皱、不缩小
            um=lambda Y:np.stack([np.bincount(A,Y[B,j]*w,n)+np.bincount(B,Y[A,j]*w,n) for j in range(3)],1)/deg[:,None]-Y
            l=um(X); X[u]+=(smooth*(l-(um(l)+l)))[u]
        X[fx]=P0[fx]
        if k%every==every-1:
            q,N=sdist(T,X[u]); m=q<gap; X[u[m]]+=N[m]*(gap-q[m])[:,None]; X[fx]=P0[fx]
    d=X[B]-X[A]; r=np.linalg.norm(d,axis=1)/L; print('摆位边长比 1/10/50/90/99%%：',np.percentile(r,[1,10,50,90,99]).round(3),flush=True)
    return X[rt]

def folds(W,front,cy,lst):
    """松褶的起头：布摆好以后，在给定的几条线上鼓起一道软棱、旁边陷一点，静止形状里就带着，再交给布料去落。lst：[(折线[(x,z)..], 半宽, 高)]，朝外量"""
    from collar import crv
    W=W.copy(); c=W-np.array((0,cy,0)); c[:,2]=0; o=c/(np.linalg.norm(c,axis=1)[:,None]+1e-9); d=np.zeros(len(W)); q=W[:,[0,2]]
    for pts,w,h in lst:
        C=crv(np.array(pts,float),24,3); a,b=C[:-1],C[1:]; ab=b-a; best=np.full(len(W),9.); u=np.zeros(len(W)); s=np.zeros(len(W))
        for i in range(len(a)):
            r=q-a[i]; t=np.clip(r@ab[i]/(ab[i]@ab[i]),0,1); e=r-t[:,None]*ab[i]; l=np.linalg.norm(e,axis=1); sg=np.sign(ab[i][0]*r[:,1]-ab[i][1]*r[:,0])*np.sign(ab[i][0]+1e-9); m=l<best; best[m]=l[m]; u[m]=(l*sg)[m]; s[m]=((i+t)/len(a))[m]
        d+=h*np.sin(np.pi*np.clip(.08+.92*s,0,1))**.7*(np.exp(-(u/w)**2)-.45*np.exp(-((u+1.7*w)/w)**2))      # 棱下面跟一道浅谷
    return W+o*(d*front)[:,None]

def feet_file(pre=None):
    """鞋袜：shoes2/feet.npz，由 shoes2npz.py 从 shoes2/鞋袜.blend 转出（只存左脚，右脚镜像）"""
    return R+'shoes2/feet.npz'
