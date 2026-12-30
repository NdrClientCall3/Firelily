# 躯干侧光灰模：-- 身体.blend 头.blend 标签
import sys; sys.path.insert(0,'G:/Firelily_game/model3d/body2/steps'); from withhead import *
bf,hf,tag=sys.argv[sys.argv.index('--')+1:][:3]; bpy.ops.wm.open_mainfile(filepath=bf); sc=bpy.context.scene; B=bpy.data.objects['身体']; B.hide_render=False
with bpy.data.libraries.load(hf) as (s,t): t.objects=['头']
hd=t.objects[0]; sc.collection.objects.link(hd); m=bpy.data.materials.new('灰'); m.use_nodes=True; bs=m.node_tree.nodes['Principled BSDF']; bs.inputs['Base Color'].default_value=(.62,.62,.61,1); bs.inputs['Roughness'].default_value=.9
for o in(B,hd):
    for i in range(len(o.data.materials)): o.data.materials[i]=m
r=sc.render; r.engine='BLENDER_EEVEE_NEXT'; r.film_transparent=False; r.image_settings.file_format='PNG'; sc.view_settings.view_transform='Standard'; sc.eevee.taa_render_samples=32; w=sc.world=bpy.data.worlds.new('w'); w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.045,.047,.055,1)
def sun(e,sh): l=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN')); l.data.energy=e; l.data.angle=.12; l.data.use_shadow=sh; sc.collection.objects.link(l); return l
K,Fi=sun(3.2,True),sun(.5,False); c=(0,-.01,1.0); V={'正':(0,0),'侧':(90,0),'背':(180,0),'半侧':(-35,4),'背半侧':(145,4),'俯':(-20,25)}
for n,(yaw,pit) in V.items():
    wd,h,pp=(.62,.80,1100); t,p=math.radians(yaw),math.radians(pit); back=np.array([math.sin(t)*math.cos(p),-math.cos(t)*math.cos(p),math.sin(p)]); right=np.array([math.cos(t),math.sin(t),0]); up=np.cross(back,right); cd=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',cd); sc.collection.objects.link(o); cd.type='ORTHO'; cd.ortho_scale=max(wd,h); pos=np.array(c)+back*3; o.matrix_world=Matrix([[right[j],up[j],back[j],pos[j]] for j in range(3)]+[[0,0,0,1]]); sc.camera=o
    K.matrix_world=Vector((-right if n!='半侧' else right)*.82+up*.34+back*.46).to_track_quat('Z','Y').to_matrix().to_4x4(); Fi.matrix_world=Vector(right*.6+back*.8).to_track_quat('Z','Y').to_matrix().to_4x4(); r.resolution_x=round(wd*pp); r.resolution_y=round(h*pp); r.resolution_percentage=100; r.filepath=TMP+'F_%s_%s.png'%(tag,n); bpy.ops.render.render(write_still=True)
