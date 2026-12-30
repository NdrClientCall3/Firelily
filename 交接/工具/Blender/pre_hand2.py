import bpy,math,sys,numpy as np,bmesh
from mathutils import Vector,Matrix
O,bend=sys.argv[-2],float(sys.argv[-1]); o=bpy.data.objects['宵宫_mesh']; arm=bpy.data.objects['宵宫_arm']; B=arm.data.bones
mats=[m.name if m else '' for m in o.data.materials]
def H(n): return arm.matrix_world@B[n].head_local
wh=H('手首.L'); X=(H('中指１.L')-wh).normalized(); Y=H('人指１.L')-H('小指１.L'); Y=(Y-X*Y.dot(X)).normalized(); Z=X.cross(Y)
me=o.data; M=o.matrix_world
keep=[p.index for p in me.polygons if mats[p.material_index] in('肌','指甲') and (M@Vector(me.vertices[p.vertices[0]].co)-wh).dot(X)>-.02 and (M@Vector(me.vertices[p.vertices[0]].co)).x>.4]
from collections import defaultdict
gi={g.index:g.name for g in o.vertex_groups}; vs=sorted({v for i in keep for v in me.polygons[i].vertices}); ix={v:i for i,v in enumerate(vs)}
# 手动蒙皮：把手指骨绕横轴弯
pose={}
def mat(b):
    if b.name in pose: return pose[b.name]
    P=mat(b.parent) if b.parent else Matrix.Identity(4); n=b.name; a=0
    if n[:2] in('人指','中指','薬指','小指') and n[2] in'１２３': a=bend*{'１':75,'２':95,'３':55}[n[2]]
    if n[:2]=='親指' and n[2] in '１２': a=bend*35
    h=arm.matrix_world@b.head_local; ax=Y if n[:2]!='親指' else (X*.5+Z*.6+Y*.2).normalized(); R=Matrix.Translation(h)@Matrix.Rotation(math.radians(a*SG),4,ax)@Matrix.Translation(-h); pose[n]=P@R; return pose[n]
SG=1; Q=[]
for v in vs:
    q=M@me.vertices[v].co; r=Vector((0,0,0)); s=0
    for g in me.vertices[v].groups:
        n=gi[g.group]
        if n in B and g.weight>0: r+=g.weight*(mat(B[n])@q); s+=g.weight
    Q.append(r/s if s else q)
nm=bpy.data.meshes.new('h'); nm.from_pydata(Q,[],[[ix[v] for v in me.polygons[i].vertices] for i in keep]); bm=bmesh.new(); bm.from_mesh(nm); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bmesh.ops.join_triangles(bm,faces=bm.faces,angle_face_threshold=1.2,angle_shape_threshold=1.2); bm.to_mesh(nm); print('N',len(bm.verts),len(bm.faces))
for p in nm.polygons: p.use_smooth=True
sc=bpy.context.scene
for x in bpy.data.objects: x.hide_render=True
for i,c in ((0,(.78,.78,.78,1)),(1,(.03,.03,.03,1))):
    m=bpy.data.materials.new('m%d'%i); m.diffuse_color=c; d=nm.copy(); d.materials.clear(); d.materials.append(m); ob=bpy.data.objects.new('o%d'%i,d); sc.collection.objects.link(ob)
    if i: md=ob.modifiers.new('w','WIREFRAME'); md.thickness=.0005; md.offset=1
sc.render.engine='BLENDER_WORKBENCH'; sc.display.shading.light='STUDIO'; sc.display.shading.color_type='MATERIAL'; sc.use_nodes=False; sc.render.resolution_x=sc.render.resolution_y=440; sc.render.resolution_percentage=100; sc.render.image_settings.file_format='PNG'; sc.view_settings.view_transform='Standard'
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.type='ORTHO'; cam.data.ortho_scale=.2; c=wh+X*.07
for k,d in {'1':Z,'2':-Z,'3':Y,'4':(Z+Y*.8).normalized(),'5':(-Z+Y*.8).normalized()}.items():
    x=X.cross(d).normalized(); y=d.cross(x); cam.matrix_world=Matrix(((x.x,y.x,d.x,c.x+d.x),(x.y,y.y,d.y,c.y+d.y),(x.z,y.z,d.z,c.z+d.z),(0,0,0,1))); sc.render.filepath=f'{O}/{bend}_{k}.png'; bpy.ops.render.render(write_still=True)
