# 视频 1424 秒起的合并方式：头、身体并成一个网格，脖口焊接；头的点、形变、属性一概不动
import sys; sys.path.insert(0,'G:/Firelily_game/model3d/body3/tools')
from ops import *
m=M.load('steps/06.json'); m.fix(); m.bm.verts.index_update(); P,F=m.data(); d=json.load(open('steps/06.json')); P=P/1000
mat=[f.material_index for f in m.bm.faces]; BL=[v[m.bl] for v in m.bm.verts]; SB=[v[m.sb] for v in m.bm.verts]
bpy.ops.wm.open_mainfile(filepath=R3+'输入/头.blend'); sc=bpy.context.scene
ob=bpy.data.objects['头']; me=ob.data; h0=np.array([[v.co[:] for v in me.vertices]]); K0={k.name:np.array([p.co[:] for p in k.data]) for k in me.shape_keys.key_blocks}; nh=len(me.vertices)
MT=[]
for n,c in (('form',(.80,.79,.77,1)),('skin',(.98,.88,.80,1)),('nail',(.96,.78,.74,1))):
    q=bpy.data.materials.get(n) or bpy.data.materials.new(n); q.diffuse_color=c; me.materials.append(q); MT.append(len(me.materials)-1)
b=bmesh.new(); b.from_mesh(me); b.verts.ensure_lookup_table(); sh=[b.verts.layers.shape[k] for k in b.verts.layers.shape.keys()]
fl=b.verts.layers.float; lb=fl.get('_BL') or fl.new('_BL'); ls=fl['_SB']; b.verts.ensure_lookup_table()
hv=list(b.verts); ring=[v for v in hv if v.co.z<1.2665 and v.is_boundary]; V=[]
for p,x,y in zip(P,BL,SB):
    c=Vector(p); t=[v for v in ring if (v.co-c).length<2e-4] if p[2]>1.2645 else []
    if t: V.append(t[0]); continue
    v=b.verts.new(c); v[lb]=x; v[ls]=y
    for s in sh: v[s]=c
    V.append(v)
print('脖口焊上',sum(v in set(ring) for v in V),'/',len(ring))
for f,q in zip(F,mat): g=b.faces.new([V[i] for i in f]); g.material_index=MT[q]; g.smooth=True
b.normal_update(); bad=[e for e in b.edges if len(e.link_faces)==2 and not e.is_contiguous]; print('接缝反面',len(bad))
b.to_mesh(me); b.free(); me.update()
h1=np.array([[v.co[:] for v in me.vertices[:nh]]]); print('头的点移动最大毫米',np.abs(h1-h0).max()*1000,'形变差',max(np.abs(np.array([p.co[:] for p in me.shape_keys.key_blocks[k].data[:nh]])-x).max() for k,x in K0.items()))
ob.name='头身'; me.name='头身'
# 脚的细线，左右各一份
OFF=Vector(json.load(open('steps/脚平移.json'))['OFF'])/1000
with bpy.data.libraries.load(os.environ.get('JIAO',R3+'脚/脚.blend')) as (s,t): t.objects=[x for x in s.objects if x=='脚_细线']
if t.objects:
    L=t.objects[0]; L.name='脚_细线_L'; L.data.transform(Matrix.Translation(OFF)); sc.collection.objects.link(L)
    R=L.copy(); R.data=L.data.copy(); R.name='脚_细线_R'; R.data.transform(Matrix.Scale(-1,4,(1,0,0))); R.data.flip_normals(); sc.collection.objects.link(R)
else: print('这只脚没有 脚_细线，跳过')
if os.path.exists('steps/手线.json'):
    q=json.load(open('steps/手线.json')); ml=bpy.data.materials.get('mline') or bpy.data.materials.new('mline')
    for s_,sx in (('L',1),('R',-1)):
        a=bpy.data.meshes.new('手_细线_'+s_); a.from_pydata([[p[0]*sx/1000,p[1]/1000,p[2]/1000] for p in q['P']],[],[f if sx>0 else f[::-1] for f in q['F']]); a.materials.append(ml); sc.collection.objects.link(bpy.data.objects.new('手_细线_'+s_,a))
bpy.ops.wm.save_as_mainfile(filepath=R3+'steps/07_调直前.blend',compress=True)
from collections import Counter
print('面',len(me.polygons),Counter(len(p.vertices) for p in me.polygons),[(x.name) for x in me.materials],Counter(me.materials[p.material_index].name for p in me.polygons))
