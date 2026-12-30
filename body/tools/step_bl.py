# npz -> .blend（低面 + 镜像 + 细分修改器）并用工作台出图：左半平面着色带线、整头平滑淡线
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np; from bl import *; import cams
src,out,pre,vs=sys.argv[sys.argv.index('--')+1:][:4]
clear(); d=np.load(src); ob=mesh('头',d['P'],[[int(v) for v in f if v>=0] for f in d['F']],sub=int(d['sub']),smooth=False)
m=ob.modifiers.get('细分')
if m: m.show_on_cage=True
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out),compress=True)
if m: m.show_render=False; m.show_viewport=False
w=ob.copy(); w.data=ob.data.copy(); bpy.context.scene.collection.objects.link(w); wm=w.modifiers.new('线','WIREFRAME'); wm.thickness=.0009; wm.use_even_offset=False; wm.offset=0; wm.use_boundary=True
sc=bpy.context.scene; sc.render.engine='BLENDER_WORKBENCH'; sh=sc.display.shading; sh.light='STUDIO'; sh.color_type='MATERIAL'; sh.background_type='VIEWPORT'; sh.background_color=(.4,.4,.4); sh.show_cavity=False
a=bpy.data.materials.new('a'); a.diffuse_color=(.62,.62,.62,1); b=bpy.data.materials.new('b'); b.diffuse_color=(.03,.03,.03,1); ob.data.materials.append(a); w.data.materials.append(b)
sc.render.image_settings.file_format='PNG'; sc.view_settings.view_transform='Standard'; sc.display.render_aa='8'
for v in vs.split(','): camera(cams.CAM[v],400,600,1); render(os.path.abspath(pre+'_'+v+'.png'))
