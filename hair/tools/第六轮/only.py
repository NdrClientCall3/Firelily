# 只留某些片，和教程同角度的灰模+线框：blender -b x.blend --python only.py -- 前缀,.. 输出 yaw_pitch,.. 倍数 [head]
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,wb
a=sys.argv[sys.argv.index('--')+1:]; keep=tuple(a[0].split(','))
for o in bpy.data.collections['头发'].objects: o.hide_render=not o.name.startswith(keep)
if 'head' not in a:
    for o in bpy.data.objects:
        if o.name not in bpy.data.collections['头发'].objects: o.hide_render=True
wb.setup('gray')
if 'head' in a: wb.hide_extra()
k0=bpy.data.materials.new('线'); k0.diffuse_color=(.02,.02,.03,1)
for o in list(bpy.data.collections['头发'].objects):
    if o.hide_render: continue
    cu=bpy.data.curves.new('w','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.00022; cu.bevel_resolution=0; cu.materials.append(k0); V=[v.co for v in o.data.vertices]
    for e in o.data.edges: q=cu.splines.new('POLY'); q.points.add(1); q.points[0].co=(*V[e.vertices[0]],1); q.points[1].co=(*V[e.vertices[1]],1)
    c=bpy.data.objects.new('w',cu); bpy.context.scene.collection.objects.link(c)
g=bpy.data.materials.new('灰'); g.diffuse_color=(.62,.62,.62,1)
for o in bpy.data.objects:
    if o.type=='MESH': o.data.materials.clear(); o.data.materials.append(g)
bpy.context.scene.display.shading.color_type='MATERIAL'
for v in a[2].split(','): wb.render('y'+v,float(a[3]),a[1]+'_'+v+'.png')
