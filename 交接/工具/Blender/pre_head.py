import bpy,math,sys
from mathutils import Vector
O,part=sys.argv[-2],int(sys.argv[-1]); sc=bpy.context.scene
sc.render.use_compositing=True; sc.render.resolution_x=sc.render.resolution_y=360; sc.render.resolution_percentage=100; sc.view_settings.view_transform='Standard'; sc.eevee.taa_render_samples=8; sc.render.image_settings.file_format='PNG'; sc.render.film_transparent=False
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.lens=120; cam.data.clip_start=.01
t=Vector((0,-.02,1.79)); S=.36; D=S*120/36; L=bpy.data.objects['面部阴影调整']; SU=bpy.data.objects['sun']; a0=L.rotation_euler.z; b0=SU.rotation_euler.z
for i,l in enumerate((0,40,90)):
  if i!=part: continue
  L.rotation_euler.z=a0+math.radians(l); SU.rotation_euler.z=b0+math.radians(l); bpy.context.view_layer.update()
  for y,p in ((-60,5),(-30,5),(0,5),(30,5),(60,5),(0,30),(150,5)):
    a,b=math.radians(y),math.radians(p); d=Vector((math.sin(a)*math.cos(b),-math.cos(a)*math.cos(b),math.sin(b))); cam.location=t+d*D; cam.rotation_euler=d.to_track_quat('Z','Y').to_euler(); sc.render.filepath=f'{O}/{l}_{y}_{p}.png'; bpy.ops.render.render(write_still=True)
