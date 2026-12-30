import bpy,math,sys
from mathutils import Vector
O=sys.argv[-1]; sc=bpy.context.scene; sc.render.resolution_x=sc.render.resolution_y=400; sc.render.resolution_percentage=100; sc.view_settings.view_transform='Standard'; sc.eevee.taa_render_samples=8; sc.render.image_settings.file_format='PNG'
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.lens=120; cam.data.clip_start=.01; t=Vector((0,-.04,1.76)); D=.2*120/36
for i,y in enumerate((30,38,46,50,54,58,64,72)):
    a,b=math.radians(-y),math.radians(3); d=Vector((math.sin(a)*math.cos(b),-math.cos(a)*math.cos(b),math.sin(b))); cam.location=t+d*D*1.25; cam.rotation_euler=d.to_track_quat('Z','Y').to_euler(); sc.render.filepath=f'{O}/pre_{i}.png'; bpy.ops.render.render(write_still=True)
