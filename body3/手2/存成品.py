# 写 手.blend：集合"手"（手、手_细线）、"骨架"（骨头形体 + 骨架 armature）
import bpy,json,numpy as np
from mathutils import Vector
d=json.load(open('G:/Firelily_game/model3d/body3/手2/tmp/final.json')); bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
C={n:bpy.data.collections.new(n) for n in('手','骨架')}; [sc.collection.children.link(c) for c in C.values()]
def mat(n,c): m=bpy.data.materials.new(n); m.diffuse_color=(*c,1); return m
def mesh(n,P,F,col,ms,idx=None):
    me=bpy.data.meshes.new(n); me.from_pydata(P,[],F); [me.materials.append(m) for m in ms]
    if idx: me.polygons.foreach_set('material_index',idx)
    me.polygons.foreach_set('use_smooth',[True]*len(F)); me.update(); o=bpy.data.objects.new(n,me); C[col].objects.link(o); return o
o=mesh('手',d['P'],d['F'],'手',[mat('skin',(.98,.88,.80)),mat('nail',(.96,.78,.74))],d['mat'])
for a,v in(('_BL',d['BL']),('_SB',d['SB'])): o.data.attributes.new(a,'FLOAT','POINT').data.foreach_set('value',v)
W=np.array(d['W'])
for j,n in enumerate(d['bn']):
    g=o.vertex_groups.new(name=n)
    for i in np.nonzero(W[:,j])[0]: g.add([int(i)],float(W[i,j]),'REPLACE')
mesh('手_细线',d['LP'],d['LF'],'手',[mat('mline',(.37,.23,.20))])
bm=mat('bone',(.93,.88,.76))
for n,P,F in d['bones']: x=mesh('骨_'+n,P,F,'骨架',[bm]); x.hide_render=True
ar=bpy.data.armatures.new('手_骨架'); A=bpy.data.objects.new('手_骨架',ar); C['骨架'].objects.link(A); bpy.context.view_layer.objects.active=A; bpy.ops.object.mode_set(mode='EDIT')
for n in d['bn']: j=d['J'][n]; b=ar.edit_bones.new(n); b.head=j['head']; b.tail=j['tail']; b.align_roll(Vector(j['up'])); 
for n in d['bn']:
    if d['J'][n]['parent']: ar.edit_bones[n].parent=ar.edit_bones[d['J'][n]['parent']]; ar.edit_bones[n].use_connect=n[2]!='1'
bpy.ops.object.mode_set(mode='OBJECT')
m=o.modifiers.new('骨架','ARMATURE'); m.object=A; m=o.modifiers.new('细分','SUBSURF'); m.levels=2; m.render_levels=2
bpy.ops.wm.save_as_mainfile(filepath='G:/Firelily_game/model3d/body3/手2/手.blend',compress=True)
import bmesh
b=bmesh.new(); b.from_mesh(o.data); bd=[e for e in b.edges if e.is_boundary]; R=np.array([v.co[:] for v in {v for e in bd for v in e.verts}])*1000
print('面',len(b.faces),'四边',all(len(f.verts)==4 for f in b.faces),'甲面',sum(p.material_index for p in o.data.polygons),'非流形',sum((not e.is_manifold and not e.is_boundary) for e in b.edges),'反面',sum(len(e.link_faces)==2 and not e.is_contiguous for e in b.edges),'腕口点',len(R),'中心',R.mean(0).round(2),'宽厚',np.ptp(R,0).round(2),'每点最多骨',int((W>0).sum(1).max()))
