# 膝、肘、脖根近景：-- 身体.blend 头.blend 标签 。灰模（工作台）和上色（EEVEE）各一套
import sys; sys.path.insert(0,'G:/Firelily_game/model3d/body2/steps'); import re; from withhead import *
bf,hf,tag=sys.argv[sys.argv.index('--')+1:][:3]; src=open(ST+'Dtoon.py',encoding='utf8').read()
bpy.ops.wm.open_mainfile(filepath=bf); sc=bpy.context.scene; B=bpy.data.objects['身体']; LN=bpy.data.objects.get('细线'); B.hide_render=False
with bpy.data.libraries.load(hf) as (s,t): t.objects=[n for n in s.objects if not any(k in n for k in SKIP) and '备份' not in n]
L=[]
for o in t.objects:
    if o.type=='MESH' and not o.hide_render: o.name='keep_'+o.name; sc.collection.objects.link(o); L.append(o)
V={'膝正':(0,0,(.057,0,.46),.20,.24,3000),'膝侧':(90,0,(.057,0,.46),.20,.24,3000),'膝背':(180,0,(.057,0,.46),.20,.24,3000),'膝半':(-38,4,(.057,0,.46),.20,.24,3000),'膝背斜':(192,3,(0,0,.45),.30,.36,2000),'肘后':(165,4,(.238,0,.975),.20,.24,3000),'肘前':(-20,0,(.238,0,.975),.20,.24,3000),'肘侧':(75,4,(.238,0,.975),.20,.24,3000),'脖正':(0,0,(0,0,1.25),.20,.12,3000),'脖侧':(90,0,(0,0,1.25),.20,.12,3000),'脖背':(160,8,(0,0,1.25),.20,.12,3000)}
r=sc.render; r.film_transparent=False; r.image_settings.file_format='PNG'; sc.view_settings.view_transform='Standard'
if not sc.world: sc.world=bpy.data.worlds.new('w')
def cam(n):
    yaw,pit,c0,wd,h,pp=V[n]; t,p=math.radians(yaw),math.radians(pit); back=np.array([math.sin(t)*math.cos(p),-math.cos(t)*math.cos(p),math.sin(p)]); right=np.array([math.cos(t),math.sin(t),0]); up=np.cross(back,right); cd=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',cd); sc.collection.objects.link(o); cd.type='ORTHO'; cd.ortho_scale=max(wd,h); cd.clip_start=.01; pos=np.array(c0)+back*3; o.matrix_world=Matrix([[right[j],up[j],back[j],pos[j]] for j in range(3)]+[[0,0,0,1]]); sc.camera=o; r.resolution_x=round(wd*pp); r.resolution_y=round(h*pp); r.resolution_percentage=100; return back,right,up
# 灰模
r.engine='BLENDER_WORKBENCH'; sc.display.render_aa='16'; sh=sc.display.shading; sh.light='STUDIO'; sh.color_type='SINGLE'; sh.single_color=(.62,.63,.64); sh.show_specular_highlight=False; sh.show_cavity=False; sh.background_type='VIEWPORT'; sh.background_color=(.055,.055,.06)
for n in V: cam(n); r.filepath=TMP+'E_%s_灰_%s.png'%(tag,n); bpy.ops.render.render(write_still=True)
# 上色：材质和描边照 Dtoon.py
a=src.index("lin=lambda"); b=src.index("S=[edge(B"); exec(src[a:b]); S=[edge(B,.0004)]+[edge(o,.0004) for o in L if o.name.startswith('keep_头')]
a=src.index("r=sc.render"); b=src.index("c=(0,-.01,.80)"); exec(src[a:b]); sc.eevee.taa_render_samples=24
for n in V:
    back,right,up=cam(n); 
    for s in S: s.thickness=1.0/V[n][5]
    sun.matrix_world=Vector(back*.60-right*.55+up*.55).to_track_quat('Z','Y').to_matrix().to_4x4(); r.filepath=TMP+'E_%s_色_%s.png'%(tag,n); bpy.ops.render.render(write_still=True)
