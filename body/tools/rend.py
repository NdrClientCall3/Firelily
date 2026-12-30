# blender -b --factory-startup --python rend.py -- 输入(.npz/.blend) 输出前缀 视角,... [k] [wire] [noeye]
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,bmesh,numpy as np
from bl import *; import cams
a=sys.argv[sys.argv.index('--')+1:]; src,out,vs=a[:3]; k=float(a[3]) if len(a)>3 else 1; wire='wire' in a; eye='noeye' not in a
if src.endswith('.blend'): bpy.ops.wm.open_mainfile(filepath=src)
else:
    clear(); d=np.load(src,allow_pickle=True); mesh('头',d['P'],[[int(v) for v in f if v>=0] for f in d['F']],sub=int(d['sub']))
for o in bpy.data.objects:
    if o.name.startswith(('描边壳','低面','鼻','双眼皮x')): o.hide_render=True
objs=[o for o in bpy.data.objects if o.type=='MESH' and not o.hide_render]
def eyeplug(o):
    """临时眼球片：把眼框内圈边界补成微凹的面，只为看灰模，不存"""
    bm=bmesh.new(); dg=bpy.context.evaluated_depsgraph_get(); bm.from_object(o,dg); bm.verts.ensure_lookup_table()
    seen=set(); V=[];F=[]
    for e in bm.edges:
        if not e.is_boundary or e in seen: continue
        lp=[];st=[e]; 
        while st:
            x=st.pop()
            if x in seen: continue
            seen.add(x); lp.append(x)
            for v in x.verts: st+= [y for y in v.link_edges if y.is_boundary and y not in seen]
        vs={v for x in lp for v in x.verts}; c=sum((v.co for v in vs),Vector())/len(vs)
        if len(lp)>100 or not(.03<abs(c.x)<.075 and c.y<-.08 and c.z>1.36): continue
        # 按环顺序
        v0=lp[0].verts[0]; order=[v0]; pe=lp[0]; v=lp[0].other_vert(v0)
        while v is not v0:
            order.append(v); pe=[y for y in v.link_edges if y in lp and y is not pe][0]; v=pe.other_vert(v)
        n=len(order); b=len(V); Q=np.array([p.co[:] for p in order]); X=np.c_[Q[:,0]-c.x,Q[:,2]-c.z,(Q[:,0]-c.x)**2,np.ones(n)]; K=np.linalg.lstsq(X,Q[:,1],rcond=None)[0]
        for r in range(9):
            t=1-r/8
            for i,p in enumerate(order):
                q=c+(p.co-c)*t; pl=np.array([q.x-c.x,q.z-c.z,(q.x-c.x)**2,1])@K; V.append((q.x,pl+(Q[i,1]-X[i]@K)*t**6-7*S,q.z))      # 往前放到贴近眼皮
        for r in range(8):
            for i in range(n): F.append((b+r*n+i,b+r*n+(i+1)%n,b+(r+1)*n+(i+1)%n,b+(r+1)*n+i))
    if V:
        me=bpy.data.meshes.new('占位眼'); me.from_pydata(V,[],F); me.update()
        for p in me.polygons: p.use_smooth=True
        q=bpy.data.objects.new('占位眼',me); bpy.context.scene.collection.objects.link(q)
        # 朝外
        f=me.polygons[0].normal
        if sum(p.normal.y for p in me.polygons)>0: me.flip_normals()
if eye: eyeplug(objs[0])
setup()
for v in vs.split(','):
    camera(cams.CAM[v],cams.W,cams.H,k); render(os.path.abspath(out+'_'+v+'.exr'))
if wire:
    # 线框：控制网的边显示在细分曲面上（工作台渲染）
    sc=bpy.context.scene; sc.render.engine='BLENDER_WORKBENCH'; sc.render.film_transparent=False; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_depth='8'
    sh=sc.display.shading; sh.light='MATCAP'; sh.studio_light='basic_grey.exr' if False else sh.studio_light; sh.color_type='SINGLE'; sh.single_color=(.72,.72,.72); sh.show_object_outline=True
    sc.display.render_aa='16'; sc.view_settings.view_transform='Standard'
    if sc.world: sc.world.color=(.4,.4,.4)
    sh.background_type='VIEWPORT'; sh.background_color=(.4,.4,.4)
    dg=bpy.context.evaluated_depsgraph_get(); L=[]
    for o in objs:
        s=[m for m in o.modifiers if m.type=='SUBSURF']; lv=s[0].levels if s else 0
        bm=bmesh.new(); bm.from_mesh(o.data)
        n0=len(o.data.vertices)
        # 求控制边在细分后曲面上的折线：用 subsurf 的 optimal display 不可渲染，改为用自写细分标记
        import cc
        P=np.array([v.co[:] for v in o.data.vertices]); F=[list(p.vertices) for p in o.data.polygons]; cen=[i for i in range(n0) if abs(P[i,0])<1e-7] if any(m.type=='MIRROR' for m in o.modifiers) else []
        if any(m.type=='MIRROR' for m in o.modifiers): idx,sg,G,mp=cc.mirror(n0,F,cen); P=P[idx]; P[:,0]*=np.where(sg==0,0,sg)
        else: G=F
        E0=list(cc.edges_of(G)); paths={e:[e[0],e[1]] for e in E0}; X=P
        for _ in range(max(lv,2)):
            n=len(X); ek={e:i for i,e in enumerate(cc.edges_of(G))}
            for e,p in paths.items():
                q=[p[0]]
                for x,y in zip(p,p[1:]): q+=[n+ek[(min(x,y),max(x,y))],y]
                paths[e]=q
            X,G=cc.subdiv(G,X)
        L+= [X[p] for p in paths.values()]
        # 用自写细分结果代替（线和面同源）
        me=bpy.data.meshes.new('w'); me.from_pydata(X.tolist(),[],G); me.update(); 
        for p in me.polygons: p.use_smooth=True
        q=bpy.data.objects.new('w',me); sc.collection.objects.link(q); o.hide_render=True
    cu=bpy.data.curves.new('l','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.00033; cu.bevel_resolution=1
    for p in L: s=cu.splines.new('POLY'); s.points.add(len(p)-1); s.points.foreach_set('co',np.c_[p,np.ones(len(p))].ravel())
    lo=bpy.data.objects.new('l',cu); sc.collection.objects.link(lo); m=bpy.data.materials.new('k'); m.diffuse_color=(.02,.02,.02,1); cu.materials.append(m)
    m2=bpy.data.materials.new('g'); m2.diffuse_color=(.62,.62,.62,1); sh.color_type='MATERIAL'
    for q in bpy.data.objects:
        if q.type=='MESH' and q.name.startswith(('w','占位')): q.data.materials.clear(); q.data.materials.append(m2)
    sh.light='STUDIO'
    for v in vs.split(','):
        camera(cams.CAM[v],cams.W,cams.H,k); render(os.path.abspath(out+'_'+v+'_w.png'))
