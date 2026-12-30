# blender --python rposes.py -- poses.npz views.json ：每个姿势一个网格（细分一档），按 views 出灰模
import bpy,numpy as np,json,math,sys,os; from mathutils import Matrix
a=sys.argv[sys.argv.index('--')+1:]; d=np.load(a[0]); V=json.load(open(a[1],encoding='utf8')); sub=int(a[2]) if len(a)>2 else 1
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.world=bpy.data.worlds.new('w'); sc.world.color=(.6,.6,.6)
ms=[]
for n,c in(('skin',(.80,.80,.80,1)),('top',(.88,.88,.88,1)),('sh',(.80,.80,.82,1))): m=bpy.data.materials.new(n); m.diffuse_color=c; ms.append(m)
O={}; F=d['F']; keep=d['part']!=10
def mk(n,P,F,mat,s):
    me=bpy.data.meshes.new(n); me.from_pydata(P.tolist(),[],[[int(v) for v in f if v>=0] for f in F]); me.update(); [me.materials.append(m) for m in ms]
    if mat is not None: me.polygons.foreach_set('material_index',mat.astype(np.int32))
    me.polygons.foreach_set('use_smooth',np.ones(len(F),bool)); o=bpy.data.objects.new(n,me); sc.collection.objects.link(o)
    if s: m=o.modifiers.new('s','SUBSURF'); m.levels=m.render_levels=s; m.boundary_smooth='ALL'
    return o
for n in sorted({v['pose'] for v in V}):
    O[n]=[mk(n,d['P_'+n],F[keep],d['mat'][keep],sub)]
    if 'H_'+n in d: O[n].append(mk('h'+n,d['H_'+n],d['HF'],None,0))
r=sc.render; r.engine='BLENDER_WORKBENCH'; r.image_settings.color_mode='RGB'; sc.view_settings.view_transform='Standard'; sc.display.render_aa='16'; sh=sc.display.shading; sh.light='STUDIO'; sh.studio_light=os.environ.get('SL','Default') if os.environ.get('SL') else sh.studio_light; sh.color_type='MATERIAL'; sh.show_cavity=True; sh.cavity_type='WORLD'; sh.cavity_ridge_factor=0; sh.cavity_valley_factor=.9; sh.show_specular_highlight=False
c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); sc.collection.objects.link(co); c.type='ORTHO'; c.clip_start=.01; sc.camera=co
for v in V:
    for n,l in O.items():
        for o in l: o.hide_render=n!=v['pose']
    if 'axes' in v: R,U,B=[np.array(x) for x in v['axes']]
    else:
        t,p=math.radians(v['yaw']),math.radians(v.get('pit',0)); B=np.array([math.sin(t)*math.cos(p),-math.cos(t)*math.cos(p),math.sin(p)]); R=np.array([math.cos(t),math.sin(t),0]); U=np.cross(B,R)
    w,h=v['wh']; c.ortho_scale=max(w,h); pos=np.array(v['c'])+B*4; c.clip_start=v.get('clip',.01); co.matrix_world=Matrix([[R[i],U[i],B[i],pos[i]] for i in range(3)]+[[0,0,0,1]]); r.resolution_x=round(w*v['pp']); r.resolution_y=round(h*v['pp']); r.filepath=os.path.abspath(v['out']); bpy.ops.render.render(write_still=True)
