import bpy,math,sys,numpy as np
from mathutils import Vector
O=sys.argv[sys.argv.index('--')+1]; sc=bpy.context.scene; o=bpy.data.objects['宵宫_mesh']
dg=bpy.context.evaluated_depsgraph_get(); e=o.evaluated_get(dg); me=e.to_mesh(); M=o.matrix_world
mi=[i for i,m in enumerate(o.data.materials) if m and m.name in('面','面1','面2')]
for i in mi:
    vs={v for p in me.polygons if p.material_index==i for v in p.vertices}; P=np.array([M@me.vertices[v].co for v in vs]); print('MATV',o.data.materials[i].name,len(vs),P.min(0).round(3),P.max(0).round(3))
vs={v for p in me.polygons if p.material_index in mi for v in p.vertices}; P=np.array([M@me.vertices[v].co for v in vs]); c=np.abs(P[:,0])<.01; tip=P[c][P[c][:,1].argmin()]; print('TIP',tip)
im=bpy.data.images['面.png']; im.filepath_raw=O+'/face.png'; im.file_format='PNG'; im.save()
sc.use_nodes=False; sc.render.resolution_x=sc.render.resolution_y=520; sc.render.resolution_percentage=100; sc.view_settings.view_transform='Standard'; sc.render.film_transparent=False
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.lens=120; cam.data.clip_start=.01
t=Vector((0,tip[1]+.03,tip[2]-.005)); S=.17; D=S*120/36
for y in (0,15,30,45,60,75,90):
  for p in (0,12):
    a,b=math.radians(y),math.radians(p); d=Vector((math.sin(a)*math.cos(b),-math.cos(a)*math.cos(b),math.sin(b))); cam.location=t+d*D; cam.rotation_euler=d.to_track_quat('Z','Y').to_euler(); sc.render.filepath=f'{O}/n_{p}_{y}.png'; bpy.ops.render.render(write_still=True)
