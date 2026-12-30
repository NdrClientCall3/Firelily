import bpy,math,sys
from mathutils import Vector
O=sys.argv[sys.argv.index('--')+1]; sc=bpy.context.scene
im=bpy.data.images['阴影.png']; im.filepath_raw=O+'/thr.png'; im.file_format='PNG'; im.save()
sc.use_nodes=False; sc.render.resolution_x=sc.render.resolution_y=300; sc.render.resolution_percentage=100; sc.view_settings.view_transform='Standard'; sc.eevee.taa_render_samples=8
sc.render.image_settings.file_format='PNG'
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.lens=120; cam.data.clip_start=.01
t=Vector((0,-.125,1.712)); S=.13; D=S*120/36; L=bpy.data.objects['面部阴影调整']; g=bpy.data.node_groups['面部阴影阈值控制']; r0=L.rotation_euler.z
for f in g.animation_data.drivers: print('DRV',f.data_path,f.array_index,f.driver.expression,[(v.targets[0].id and v.targets[0].id.name,v.targets[0].transform_type) for v in f.driver.variables])
for l in (0,10,25,45,70):
  L.rotation_euler.z=r0+math.radians(l); bpy.context.view_layer.update()
  dg=bpy.context.evaluated_depsgraph_get(); print('L',l,[round(i.default_value,3) for i in g.nodes['合并 XYZ.005'].inputs])
  for y in (-90,-70,-50,-30,-10,0,15,30):
    a,b=math.radians(y),math.radians(4); d=Vector((math.sin(a)*math.cos(b),-math.cos(a)*math.cos(b),math.sin(b))); cam.location=t+d*D; cam.rotation_euler=d.to_track_quat('Z','Y').to_euler(); sc.render.filepath=f'{O}/{l}_{y}.png'; bpy.ops.render.render(write_still=True)
