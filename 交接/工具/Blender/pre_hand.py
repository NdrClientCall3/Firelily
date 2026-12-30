import bpy,math,sys,numpy as np,collections
from mathutils import Vector,Matrix
O=sys.argv[-1]; o=bpy.data.objects['宵宫_mesh']; arm=bpy.data.objects['宵宫_arm']
def ch(b,d=0):
    r=[b.name]
    for c in b.children: r+=ch(c,d+1)
    return r
B=arm.data.bones; cand=[b for b in B if '手首' in b.name or b.name.lower() in('hand_l','wrist_l','左手首')]
print('CAND',[b.name for b in cand][:20])
w=[b for b in B if b.name in('左手首','手首.L')][0]; names=set(ch(w))
for n in ch(w):
    b=B[n]; print('BONE',n,'P',b.parent.name,[round(x,4) for x in b.head_local],[round(x,4) for x in b.tail_local],'len',round(b.length,4))
gi={g.index:g.name for g in o.vertex_groups}; me=o.data; M=o.matrix_world
mats=[m.name if m else '' for m in me.materials]
W={}
for v in me.vertices:
    t={gi[g.group]:g.weight for g in v.groups if g.group in gi and g.weight>.001 and gi[g.group] in B}; W[v.index]=t
hv={i for i,t in W.items() if sum(x for n,x in t.items() if n in names)>.3}
F=[p for p in me.polygons if all(v in hv for v in p.vertices) and mats[p.material_index] in('肌','指甲')]
print('FACES',len(F),collections.Counter(mats[p.material_index] for p in F),collections.Counter(len(p.vertices) for p in F))
print('MAXINF',collections.Counter(len(W[i]) for i in hv))
vs=sorted({v for p in F for v in p.vertices}); ix={v:i for i,v in enumerate(vs)}
nm=bpy.data.meshes.new('h'); nm.from_pydata([M@me.vertices[v].co for v in vs],[],[[ix[v] for v in p.vertices] for p in F]); nm.materials.append(bpy.data.materials.new('g')); h=bpy.data.objects.new('H',nm)
for p in nm.polygons: p.use_smooth=True
for x in list(bpy.data.objects):
    x.hide_render=True
sc=bpy.context.scene; sc.collection.objects.link(h); h.hide_render=False
import bmesh; bm=bmesh.new(); bm.from_mesh(nm); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); bmesh.ops.join_triangles(bm,faces=bm.faces,angle_face_threshold=1.2,angle_shape_threshold=1.2); bm.to_mesh(nm); print('QUADS',collections.Counter(len(f.verts) for f in bm.faces),'V',len(bm.verts))
P=np.array([v.co for v in nm.vertices]); print('BB',P.min(0).round(4),P.max(0).round(4))
wh=M@Vector(w.head_local) if 0 else arm.matrix_world@w.head_local; mid=arm.matrix_world@B[[n for n in ch(w) if '中指' in n][0]].head_local
X=(mid-wh).normalized(); idx=arm.matrix_world@B[[n for n in ch(w) if '人指' in n][0]].head_local; lit=arm.matrix_world@B[[n for n in ch(w) if '小指' in n][0]].head_local
Y=(idx-lit); Y=(Y-X*Y.dot(X)).normalized(); Z=X.cross(Y)
wire=bpy.data.objects.new('Wr',nm.copy()); sc.collection.objects.link(wire); wm=bpy.data.materials.new('w'); wire.data.materials.clear(); wire.data.materials.append(wm); wm.diffuse_color=(.05,.05,.05,1); md=wire.modifiers.new('w','WIREFRAME'); md.thickness=.00035; md.offset=1; nm.materials[0].diffuse_color=(.75,.75,.75,1)
sc.render.engine='BLENDER_WORKBENCH'; sc.display.shading.light='STUDIO'; sc.display.shading.color_type='MATERIAL'; sc.display.shading.show_cavity=True; sc.use_nodes=False; sc.render.resolution_x=sc.render.resolution_y=420; sc.render.resolution_percentage=100; sc.render.image_settings.file_format='PNG'; sc.view_settings.view_transform='Standard'; sc.render.film_transparent=False
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.type='ORTHO'; c=Vector(((P.min(0)+P.max(0))/2)); c=wh+X*.075; cam.data.ortho_scale=.2
V={'1':Z,'2':-Z,'3':Y,'4':-Y,'5':X,'6':(Z+Y*.8).normalized(),'7':(-Z+Y*.8).normalized(),'8':(Z-Y*.6+X*.4).normalized()}
for wr in (0,1):
    wire.hide_render=not wr
    for k,d in V.items():
        up=X if k!='5' else Z; z=d; x=up.cross(z).normalized(); y=z.cross(x); cam.matrix_world=Matrix((( x.x,y.x,z.x,c.x+z.x),(x.y,y.y,z.y,c.y+z.y),(x.z,y.z,z.z,c.z+z.z),(0,0,0,1))); sc.render.filepath=f'{O}/{wr}_{k}.png'; bpy.ops.render.render(write_still=True)
