# 把最终版的身体、头发、衣服拼成一份只供查看的 blend（不影响正式文件）
import bpy, json, sys
from mathutils import Quaternion, Vector, Euler
M='G:/Firelily_game/model3d/'; bpy.ops.wm.read_factory_settings(use_empty=False)
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
sc=bpy.context.scene
def col(n,hide=False):
    c=bpy.data.collections.new(n); sc.collection.children.link(c); c.hide_render=hide; return c
def take(path,name,keep):
    with bpy.data.libraries.load(path) as (a,b): b.objects=[n for n in a.objects if keep(n)]
    c=col(name); [c.objects.link(o) for o in b.objects if o]; return [o for o in b.objects if o]
SKIP=('低面','远眼','身体_正式','口腔隔片','描边壳')
B=take(M+'body3/火莉莉_身体_已绑定.blend','头和身体',lambda n: not n.startswith(SKIP))
arm=next(o for o in B if o.type=='ARMATURE'); arm.name='骨架_身体'
body=next(o for o in B if o.name.startswith('身体'))
# 躯干（光滑的人台，做衣服用的底子）单独放一个集合，布面的颜色；其余是露在外面的皮肤
import bmesh
fi=[i for i,m in enumerate(body.data.materials) if m and m.name.startswith('form')]
z72=lambda f:f.calc_center_median()
bm=bmesh.new(); bm.from_mesh(body.data)
def cover(f):
    c=f.calc_center_median(); return f.material_index in fi and not (c.z<.72 or abs(c.x)>.19)
trunk=lambda f: cover(f) or (.655<f.calc_center_median().z<.95 and abs(f.calc_center_median().x)<.17)
tr=body.copy(); tr.data=body.data.copy(); tr.name='躯干'; ct=col('躯干'); ct.objects.link(tr)
b=bmesh.new(); b.from_mesh(tr.data); bmesh.ops.delete(b,geom=[f for f in b.faces if not trunk(f)],context='FACES')
for f in b.faces: f.material_index=0
b.to_mesh(tr.data); b.free(); tr.data.materials.clear(); tr.data.materials.append(bpy.data.materials.new('trunk'))
bmesh.ops.delete(bm,geom=[f for f in bm.faces if trunk(f)],context='FACES')
sk=[i for i,m in enumerate(body.data.materials) if m and m.name.startswith('skin')][0]
for f in bm.faces:
    if f.material_index in fi: f.material_index=sk
bm.to_mesh(body.data); bm.free()
# 脚单独一份：穿鞋时不显示，免得从鞋面冒出来
foot=body.copy(); foot.data=body.data.copy(); foot.name='光脚'
for o,low in ((body,False),(foot,True)):
    b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.delete(b,geom=[f for f in b.faces if (f.calc_center_median().z<.115)!=low],context='FACES'); b.to_mesh(o.data); b.free()
C=take(M+'clothes/火莉莉_衣服_已绑定.blend','水手服',lambda n:n.endswith('_正式') or n=='骨架')
arm2=next(o for o in C if o.type=='ARMATURE'); arm2.name='骨架_衣服'
c1=bpy.data.collections['水手服']; c2=col('白短袖短裤（打勾显示）')
for o in C:
    if o.get('wear') in ('basetop','baseshorts'): c1.objects.unlink(o); c2.objects.link(o)
c2.objects.link(foot)
for o in [o for o in B if o.name.startswith('脚_细线')]: bpy.data.collections['头和身体'].objects.unlink(o); c2.objects.link(o)
with bpy.data.libraries.load(M+'hair2/火莉莉_头发.blend') as (a,b): b.collections=['头发']
H=b.collections[0]; sc.collection.children.link(H)
# 摆成网页里的自然站姿；头发没有绑骨架，跟着头骨走
P=json.load(open(M+'body3/bind/待机姿势.json',encoding='utf-8')); P=P[next(k for k in P if k.startswith('待机1'))]
def pose(A):
    for n,q in P['bones'].items():
        if n in('hips','spine','chest') or n.startswith(('thigh','shin','foot','toe')): continue  # 裙子在这里不会动，腿保持站直
        pb=A.pose.bones.get(n)
        if not pb: continue
        r=Quaternion((q[3],q[0],-q[2],q[1])).to_matrix(); r=Euler((0,{'uarmL':-.09,'uarmR':.09}.get(n,0),0)).to_matrix()@r; R=pb.bone.matrix_local.to_3x3()
        pb.rotation_mode='QUATERNION'; pb.rotation_quaternion=(R.inverted()@r@R).to_quaternion()
pose(arm); pose(arm2); bpy.context.view_layer.update()
hb=arm.pose.bones['head']; D=hb.matrix@hb.bone.matrix_local.inverted()
for o in H.objects: o.matrix_world=D@o.matrix_world
for A in (arm,arm2): A.hide_set(True); A.hide_render=True
for o in bpy.data.objects:
    if o.type=='MESH':
        for m in o.modifiers:
            if m.type=='SUBSURF': m.levels=max(m.levels,1)
L=bpy.data.objects.new('主光',bpy.data.lights.new('主光','SUN')); sc.collection.objects.link(L); L.rotation_euler=(.95,0,-.5); L.data.energy=3.2; L.data.angle=0
w=sc.world or bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; bg=[n for n in w.node_tree.nodes if n.type=='BACKGROUND'][0]; bg.inputs[0].default_value=(.62,.64,.68,1)
wt=w.node_tree; lp=wt.nodes.new('ShaderNodeLightPath'); wt.links.new(lp.outputs['Is Camera Ray'],bg.inputs[1]); L.data.use_shadow=False
lin=lambda h:tuple(((c/12.92) if c<=.04045 else ((c+.055)/1.055)**2.4) for c in (int(h[i:i+2],16)/255 for i in (0,2,4)))+(1,)
def toon(m,lit,dark):
    m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N=t.nodes.new; o=N('ShaderNodeOutputMaterial'); e=N('ShaderNodeEmission'); d=N('ShaderNodeBsdfDiffuse'); r=N('ShaderNodeShaderToRGB'); c=N('ShaderNodeValToRGB'); c.color_ramp.interpolation='CONSTANT'; c.color_ramp.elements[0].color=lin(dark); c.color_ramp.elements[1].color=lin(lit); c.color_ramp.elements[1].position=.12
    t.links.new(d.outputs[0],r.inputs[0]); t.links.new(r.outputs[0],c.inputs[0]); t.links.new(c.outputs[0],e.inputs[0]); t.links.new(e.outputs[0],o.inputs[0])
W=('FAFAF8','C9CDDB')
T=dict(face=('FEE7D8','FEE7D8'),ear=('FEE7D8','F0C4B4'),skin=('FEE7D8','F0C4B4'),nail=('FBD9CC','EDB9A7'),shirt=W,collar=W,skirt=W,shorts=W,sock=W,shoe=W,basetop=W,baseshorts=('F5F4F0','C6CADA'),bow=('4F78BE','3A5A9A'),buckle=('D8C48A','A8925A'),hair=('EFD094','CDA26C'),band=W,mline=('5E3A34','5E3A34'),trunk=('E9EAEF','BFC4D2'))
# 水手领的蓝条画在顶点色里，按面交给一份蓝色材质
line=bpy.data.materials.new('描边'); toon(line,'4B3026','4B3026'); line.use_backface_culling=True
for o in list(bpy.data.objects):
    if o.type!='MESH': continue
    ks=[]
    for m in o.data.materials:
        k=m.name.split('.')[0] if m else ''; ks.append(k)
        if k in T and not m.get('ok'): toon(m,*T[k]); m['ok']=1
    if set(ks)&{'skin','face','hair','shirt','collar','skirt','sock','shoe','basetop','baseshorts','bow','band','trunk'}:
        o.data.materials.append(line); s=o.modifiers.new('描边','SOLIDIFY'); s.thickness=.0014; s.offset=1; s.use_flip_normals=True; s.use_rim=False; s.material_offset=99
lc=bpy.context.view_layer.layer_collection.children; lc[c2.name].exclude=True      # 只用大纲里的勾来开关，别用 hide_viewport：那个图标默认不显示，用户打不开
sc.view_settings.view_transform='Standard'; sc.render.engine='BLENDER_EEVEE_NEXT'
for s in bpy.data.screens:
    for a in s.areas:
        if a.type=='VIEW_3D':
            for sp in a.spaces:
                if sp.type=='VIEW_3D':
                    sp.shading.type='RENDERED'; sp.overlay.show_floor=True; sp.clip_start=.01; r=sp.region_3d
                    if r: r.view_perspective='PERSP'; r.view_location=Vector((0,0,.82)); r.view_distance=3.2; r.view_rotation=Euler((1.5,0,.45)).to_quaternion()
bpy.ops.wm.save_as_mainfile(filepath=M+'查看/火莉莉_查看.blend'); print('N',len(bpy.data.objects))
if '--' in sys.argv:
    out=sys.argv[sys.argv.index('--')+1]; sc.render.resolution_x=700; sc.render.resolution_y=1000; cam=bpy.data.objects.new('相机',bpy.data.cameras.new('相机')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.lens=70; sc.render.image_settings.file_format='PNG'
    if out.endswith('短袖_'): lc['水手服'].exclude=True; lc[c2.name].exclude=False
    for i,a in enumerate((0,.6,1.57,2.6)):
        cam.rotation_euler=(1.5,0,a); cam.location=Vector((0,0,.82))+cam.rotation_euler.to_matrix()@Vector((0,0,4.4)); sc.render.filepath=out+'%d.png'%i; bpy.ops.render.render(write_still=True)
