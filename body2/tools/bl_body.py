# blender -b --factory-startup --python bl_body.py -- 输入.npz|.blend 输出.blend|- 输出前缀 "名:样式:yaw:pitch:cx:cy:cz:宽m:高m:像素每米[:sub]" ...
# 样式 g 平滑灰模 / w 平滑加控制线 / l 低面平直加线（教程样子）； 前缀 + 头发: 参数 hair 把头和头发一起放进来
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
import bpy,numpy as np,math,cc
from mathutils import Matrix
a=sys.argv[sys.argv.index('--')+1:]; src,dst,pre=a[:3]; vs=[x for x in a[3:] if ':' in x]; hair='hair' in a; head='head' in a or hair
MD='G:/Firelily_game/model3d/'
MN=['skin','basetop','baseshorts']; MC=[(.80,.80,.80,1),(.88,.88,.88,1),(.80,.80,.82,1)]
def mats():
    o=[]
    for n,c in zip(MN,MC):
        m=bpy.data.materials.get(n) or bpy.data.materials.new(n); m.diffuse_color=c; o.append(m)
    return o
if src.endswith('.npz'):
    bpy.ops.wm.read_factory_settings(use_empty=True); d=np.load(src); P,F=d['P'],d['F']
    me=bpy.data.meshes.new('素体'); me.from_pydata(P.tolist(),[],F.tolist()); me.update()
    for m in mats(): me.materials.append(m)
    me.polygons.foreach_set('material_index',d['mat'].astype(np.int32)); me.polygons.foreach_set('use_smooth',np.ones(len(F),bool))
    pv=np.zeros(len(P),int); 
    for f,p in zip(F,d['part']): pv[f]=np.where(pv[f]==0,p,np.minimum(pv[f],p) if p not in(9,) else pv[f])
    at=me.attributes.new('part','INT','POINT'); at.data.foreach_set('value',pv.astype(np.int32))
    ob=bpy.data.objects.new('素体',me); bpy.context.scene.collection.objects.link(ob)
    m=ob.modifiers.new('镜像','MIRROR'); m.use_clip=True; m.merge_threshold=1e-6
    m=ob.modifiers.new('细分','SUBSURF'); m.levels=1; m.render_levels=1; m.boundary_smooth='ALL'
else: bpy.ops.wm.open_mainfile(filepath=src); ob=bpy.data.objects['素体']
sc=bpy.context.scene
if not sc.world: sc.world=bpy.data.worlds.new('w')
if dst!='-': bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(dst),compress=True)
extra=[]
if head:
    f=MD+('hair/火莉莉_头发.blend' if hair else 'head/火莉莉_头.blend')
    with bpy.data.libraries.load(f) as (s,t): t.objects=list(s.objects)
    for o in t.objects:
        if o and o.type=='MESH' and not o.hide_render and '描边' not in o.name and '遮片' not in o.name and '影' not in o.name:
            sc.collection.objects.link(o); extra.append(o)
            for m in o.data.materials:
                if m: 
                    n=m.name.split('.')[0]; m.diffuse_color={'hair':(.78,.78,.78,1),'lash':(.2,.2,.2,1),'iris':(.35,.35,.35,1),'crease':(.3,.3,.3,1),'mline':(.3,.3,.3,1),'brow':(.4,.4,.4,1),'white':(.8,.8,.8,1),'spark':(.9,.9,.9,1)}.get(n,(.80,.80,.80,1))
r=sc.render; r.engine='BLENDER_WORKBENCH'; r.image_settings.file_format='PNG'; r.image_settings.color_mode='RGB'; r.film_transparent=False; sc.view_settings.view_transform='Standard'; sc.display.render_aa='16'
sh=sc.display.shading; sh.light='STUDIO'; sh.color_type='MATERIAL'; sh.background_type='VIEWPORT'; sh.show_cavity=True; sh.cavity_type='WORLD'; sh.cavity_ridge_factor=0; sh.cavity_valley_factor=.9
sh.show_specular_highlight=False
black=bpy.data.materials.new('线'); black.diffuse_color=(.02,.02,.02,1)
# 整体控制网
P=np.array([v.co[:] for v in ob.data.vertices]); F=[list(p.vertices) for p in ob.data.polygons]; mi=[p.material_index for p in ob.data.polygons]
cen=[i for i in range(len(P)) if abs(P[i,0])<1e-7]; idx,sg,G,mp=cc.mirror(len(P),F,cen); X0=P[idx]; X0[:,0]*=np.where(sg==0,0,sg); mi=mi+mi
def curves(L,nm,w):
    cu=bpy.data.curves.new(nm,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=w; cu.bevel_resolution=0
    for p in L: s=cu.splines.new('POLY'); s.points.add(len(p)-1); s.points.foreach_set('co',np.c_[p,np.ones(len(p))].ravel())
    cu.materials.append(black); o=bpy.data.objects.new(nm,cu); sc.collection.objects.link(o); return o
def obj(nm,X,G,mi,smooth):
    me=bpy.data.meshes.new(nm); me.from_pydata(X.tolist(),[],G); me.update()
    for m in mats(): me.materials.append(m)
    me.polygons.foreach_set('material_index',np.array(mi,np.int32)); me.polygons.foreach_set('use_smooth',np.full(len(G),smooth)); o=bpy.data.objects.new(nm,me); sc.collection.objects.link(o); return o
st={v.split(':')[1] for v in vs}; wmin=1/max([float(v.split(':')[9]) for v in vs] or [1])
OB={'g':[ob]}
if 'l' in st: OB['l']=[obj('l',X0,G,mi,False),curves([X0[list(e)] for e in cc.edges_of(G)],'ll',wmin*.7)]
if st&{'w','s'}:
    paths={e:[e[0],e[1]] for e in cc.edges_of(G)}; X,Gs,ms=X0,G,mi
    for _ in range(2):
        n=len(X); ek={e:i for i,e in enumerate(cc.edges_of(Gs))}
        for e,p in paths.items():
            q=[p[0]]
            for x,y in zip(p,p[1:]): q+=[n+ek[(min(x,y),max(x,y))],y]
            paths[e]=q
        ms=[m for m in ms for _i in range(4)]; X,Gs=cc.subdiv(Gs,X)
    so=obj('s',X,Gs,ms,True); OB['s']=[so]; OB['w']=[so]+([curves([X[p] for p in paths.values()],'wl',wmin*.55)] if 'w' in st else [])
allo={o for l in OB.values() for o in l}
for v in vs:
    q=v.split(':'); nm,sty=q[:2]; yaw,pit,cx,cy,cz,w,h,pp=[float(t) for t in q[2:10]]
    for o in allo: o.hide_render=o not in OB[sty]
    bgc=(.235,.235,.24) if sty=='l' else (.60,.60,.60); sh.background_color=bgc; sc.world.color=bgc
    t,p=math.radians(yaw),math.radians(pit); back=np.array([math.sin(t)*math.cos(p),-math.cos(t)*math.cos(p),math.sin(p)]); right=np.array([math.cos(t),math.sin(t),0]); up=np.cross(back,right)
    c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); sc.collection.objects.link(o); c.type='ORTHO'; c.ortho_scale=max(w,h); c.clip_start=.01; c.clip_end=30
    pos=np.array([cx,cy,cz])+back*5; o.matrix_world=Matrix([[right[i],up[i],back[i],pos[i]] for i in range(3)]+[[0,0,0,1]]); sc.camera=o
    r.resolution_x=round(w*pp); r.resolution_y=round(h*pp); r.filepath=os.path.abspath(pre+nm+'.png'); bpy.ops.render.render(write_still=True)
