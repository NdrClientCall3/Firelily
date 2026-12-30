# blender -b --python 看手.py -- 输出.png 视角组 每格宽 每格高 视野毫米 网格.npz [线宽]   网格毫米；手的坐标系
import bpy,sys,os,numpy as np,math
from mathutils import Matrix,Vector
sys.path.insert(0,'G:/Firelily_game/model3d/body3/tools'); import img
VW={'背':((0,0,1),(1,0,0)),'掌':((0,0,-1),(1,0,0)),'拇侧':((0,-1,0),(1,0,0)),'小侧':((0,1,0),(1,0,0)),'尖':((1,0,.12),(0,0,1)),
 '背半':((0,-.62,.78),(1,0,0)),'掌半':((0,-.6,-.8),(1,0,0)),'背半小':((0,.65,.76),(1,0,0)),'掌半小':((0,.62,-.78),(1,0,0)),'尖上':((.75,-.25,.6),(.2,0,1)),'尖下':((.8,.1,-.6),(0,0,1)),'腕后':((-.75,-.3,.6),(.2,0,1)),'虎口':((.45,-.8,.4),(1,0,.3))}
GRP={'侧审':[((0,1,0),(1,0,0)),((0,-1,0),(1,0,0)),((0,.65,.76),(1,0,0)),((0,.9,-.4),(1,0,0)),((0,-.62,.78),(1,0,0))],'捏近':[((0,0,-1),(1,0,0),(45,-25,-20),90),((0,-.6,-.8),(1,0,0),(45,-25,-20),90),((0,-1,0),(1,0,0),(75,-25,-30),100),((-.2,-.9,-.2),(1,0,0),(95,-20,-45),60),((.8,.1,-.6),(0,0,1),(60,-15,-30),90)],'弯':'背 掌 拇侧 掌半 尖下'.split(),'近':[((0,0,1),(1,0,0),(118,-3,-10),62),((0,-.75,.6),(1,0,0),(118,-10,-10),62),((0,-1,.05),(1,0,0),(60,-54,-30),62),((.5,0,.85),(1,0,-.4),(118,-3,-14),62),((.9,0,.4),(0,0,1),(118,0,-25),70)],'掌近':[((0,0,-1),(1,0,0),(35,-10,0),100),((0,-1,0),(1,0,0),(35,-10,-10),100),((0,.62,-.78),(1,0,0),(40,0,0),100),((.45,-.8,.4),(1,0,.3),(40,-20,-10),100),((0,0,1),(1,0,0),(50,0,0),100)],'十':'背 掌 拇侧 小侧 尖 背半 掌半 背半小 尖上 虎口'.split(),'五':'背 掌 拇侧 尖 掌半'.split(),'三':'背 掌 拇侧'.split()}
def scene(bg=(.42,.42,.42)):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.world=bpy.data.worlds.new('w'); r=sc.render; r.engine='BLENDER_WORKBENCH'; r.image_settings.file_format='PNG'; r.film_transparent=False; sc.view_settings.view_transform='Standard'; sc.display.render_aa='16'
    sh=sc.display.shading; sh.light='STUDIO'; L_=[l.name for l in bpy.context.preferences.studio_lights if l.type=='STUDIO']; print(L_); sh.studio_light=os.environ.get('LT',L_[0]); sh.color_type='MATERIAL'; sh.background_type='WORLD'; sc.world.color=bg; sh.show_specular_highlight=False; sh.show_cavity=True; sh.cavity_type='WORLD'; sh.cavity_ridge_factor=0; sh.cavity_valley_factor=.8; sc.display.matcap_ssao_distance=.006
    return sc
def mat(n,c):
    m=bpy.data.materials.get(n) or bpy.data.materials.new(n); m.diffuse_color=(*c,1); return m
def mesh(sc,n,P,F,m,smooth=True,idx=None):
    me=bpy.data.meshes.new(n); me.from_pydata((np.asarray(P)/1000).tolist(),[],[list(map(int,f)) for f in F]); 
    for x in (m if isinstance(m,list) else [m]): me.materials.append(x)
    if idx is not None: me.polygons.foreach_set('material_index',np.asarray(idx,np.int32))
    me.polygons.foreach_set('use_smooth',np.full(len(F),smooth)); me.update(); o=bpy.data.objects.new(n,me); sc.collection.objects.link(o); return o
def relight(sc,rt,u,b):
    """和提炼版同一种光：左上前方主光、正面补光、一点柔高光，边缘自然暗下去"""
    H=lambda v:v/np.linalg.norm(v); L=H(-.42*rt+.55*u+.72*b); F=H(.55*rt+.15*u+.8*b); h=H(L+b)
    for ob in sc.objects:
        if ob.type!='MESH' or ob.hide_render: continue
        me=ob.data; N=np.empty(len(me.vertices)*3); me.vertex_normals.foreach_get('vector',N); N=N.reshape(-1,3); k=np.clip(N@L,0,1); c=.13+.52*k+.17*np.clip(N@F,0,1)+.10*np.clip(N@h,0,1)**14
        a=me.color_attributes.get('L') or me.color_attributes.new('L','FLOAT_COLOR','CORNER'); vi=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',vi); mi=np.empty(len(me.polygons),np.int32); me.polygons.foreach_get('material_index',mi); lt=np.empty(len(me.polygons),np.int32); me.polygons.foreach_get('loop_total',lt); mi=np.repeat(mi,lt); D=np.array([m.diffuse_color[:3] for m in me.materials]); fl=not me.polygons[0].use_smooth
        if fl: fn=np.empty(len(me.polygons)*3); me.polygons.foreach_get('normal',fn); q=np.repeat(fn.reshape(-1,3),lt,0); cc_=.13+.52*np.clip(q@L,0,1)+.17*np.clip(q@F,0,1)
        else: cc_=c[vi]
        a.data.foreach_set('color',np.c_[(D[mi]*.92)*(np.clip(cc_,0,1)[:,None]**1.75),np.ones(len(vi))].astype(np.float32).ravel()); me.color_attributes.active_color=a; me.attributes.render_color_index=list(me.color_attributes).index(a) if a in list(me.color_attributes) else 0
def shoot(sc,views,cen,w,W,H,out,cols=5,save=True):
    r=sc.render; r.resolution_x=W; r.resolution_y=H; I=[]
    for v in views:
        b,u=VW[v] if isinstance(v,str) else v[:2]; b=np.array(b,float); b/=np.linalg.norm(b); u=np.array(u,float); u-=b*(u@b); u/=np.linalg.norm(u); rt=np.cross(u,b)
        cam=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',cam); sc.collection.objects.link(o); cam.type='ORTHO'; cam.sensor_fit='HORIZONTAL'; cam.ortho_scale=(v[3] if not isinstance(v,str) and len(v)>3 else w)/1000; cam.clip_start=.001; cam.clip_end=5
        c=np.array(v[2] if not isinstance(v,str) and len(v)>2 else cen)/1000; pos=c+b*1; o.matrix_world=Matrix([[rt[i],u[i],b[i],pos[i]] for i in range(3)]+[[0,0,0,1]]); sc.camera=o
        if r.engine=='BLENDER_WORKBENCH' and sc.display.shading.light!='FLAT': sc.display.shading.light='FLAT'; sc.display.shading.color_type='VERTEX'
        if r.engine=='BLENDER_WORKBENCH': relight(sc,rt,u,b)
        f=os.path.abspath(out)+'_t.png'; r.filepath=f; bpy.ops.render.render(write_still=True); I.append(img.load(f)); os.remove(f)
    if not save: return I
    rows=[I[i:i+cols] for i in range(0,len(I),cols)]
    for q in rows:
        while len(q)<cols: q.append(np.full_like(I[0],.66))
    img.save(out,np.concatenate([np.concatenate(q,1) for q in rows],0)); return I
def wires(sc,P,E,w,m,n='线'):
    cu=bpy.data.curves.new(n,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=w/1000; cu.bevel_resolution=0
    for p in E: s=cu.splines.new('POLY'); s.points.add(len(p)-1); s.points.foreach_set('co',np.c_[np.asarray(P)[list(p)]/1000,np.ones(len(p))].astype(np.float32).ravel())
    cu.materials.append(m); o=bpy.data.objects.new(n,cu); sc.collection.objects.link(o); return o
if __name__=='__main__':
    a=sys.argv[sys.argv.index('--')+1:]; sc=scene(); d=np.load(a[5]); mesh(sc,'手',d['P'],d['F'],[mat('g',(.88,.88,.87)),mat('n',(.88,.88,.87))],idx=d['m'] if 'm' in d.files else None)
    if 'bP' in d.files: mesh(sc,'板',d['bP'],d['bF'],mat('板',(.80,.62,.42)),False)
    if len(a)>6: wires(sc,d['P'],d['W'],float(a[6]),mat('l',(.03,.03,.03)))
    c=(d['P'].min(0)+d['P'].max(0))/2; shoot(sc,GRP[a[1]],c,float(a[4]),int(a[2]),int(a[3]),a[0])
