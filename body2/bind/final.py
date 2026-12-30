# 组装成品 blend：身体（控制网，低面，带细分修改器）、身体_正式（细分好的，网页用）、骨架。FL_DST 指定存哪
import bpy,sys,os,json,numpy as np; H=os.path.dirname(os.path.abspath(__file__)); OD=os.environ.get('FL_OUT',H); T=OD+'/tmp/'; DST=os.environ.get('FL_DST',T+'试装.blend')
z=np.load(T+'pack.npz'); RG=json.load(open(OD+'/rig.json',encoding='utf8')); src=[str(x) for x in np.load(T+'raw.npz')['src']]; bn=[str(b) for b in z['bones']]; bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
from mathutils import Vector
ar=bpy.data.armatures.new('骨架'); A=bpy.data.objects.new('骨架',ar); sc.collection.objects.link(A); bpy.context.view_layer.objects.active=A; bpy.ops.object.mode_set(mode='EDIT'); un=lambda p:Vector((p[0],-p[2],p[1]))
for b in bn: e=ar.edit_bones.new(b); e.head=un(RG[b]['head']); e.tail=un(RG[b]['tail'])
for b in bn:
    if RG[b]['parent']: ar.edit_bones[b].parent=ar.edit_bones[RG[b]['parent']]
bpy.ops.object.mode_set(mode='OBJECT'); mats=[bpy.data.materials.new(n) for n in('form','skin','nail')]
for m,c in zip(mats,((.86,.86,.85,1),(.99,.80,.70,1),(.98,.70,.64,1))): m.diffuse_color=c
def make(nm,P,F,mi,W,K,at):
    me=bpy.data.meshes.new(nm); me.from_pydata(P.tolist(),[],F.tolist()); [me.materials.append(m) for m in mats]; me.polygons.foreach_set('material_index',mi.astype(np.int32)); me.polygons.foreach_set('use_smooth',np.ones(len(F),bool)); me.update(); assert len(me.vertices)==len(P)
    for k,t,f in(('part','INT','value'),('_SB','FLOAT','value'),('_BK','FLOAT','value'),('_ON','FLOAT_VECTOR','vector'),('_PN','FLOAT_VECTOR','vector')): a=me.attributes.new(k,t,'POINT'); a.data.foreach_set(f,at[k].astype(np.int32 if t=='INT' else np.float32).ravel())
    o=bpy.data.objects.new(nm,me); sc.collection.objects.link(o)
    for j,b in enumerate(bn):
        g=o.vertex_groups.new(name=b); i=np.nonzero(W[:,j])[0]
        for v in i: g.add([int(v)],float(W[v,j]),'REPLACE')
    if len(K):
        o.shape_key_add(name='Basis')
        for n,d in zip(z['names'],K): s=o.shape_key_add(name=str(n)); s.data.foreach_set('co',(P+d).astype(np.float32).ravel()); s.value=0
    m=o.modifiers.new('骨架','ARMATURE'); m.object=A; o.parent=A; return o
at=lambda n:{k:z[k][:n] for k in('part','_SB','_BK','_ON','_PN')}
lo=make('身体',z['P0'],z['F0'],z['m0'],z['W0'],z['K0'],at(len(z['P0']))); s=lo.modifiers.new('细分','SUBSURF'); s.levels=s.render_levels=1; hi=make('身体_正式',z['P1'],z['F1'],z['m1'],z['W1'],z['K1'],at(len(z['P1']))); hi.hide_render=True; hi.hide_viewport=True
sc['说明']='由 %s 生成，见 body2/bind/说明.md'%src[0]; bpy.ops.wm.save_as_mainfile(filepath=DST,compress=True); print('存',DST,len(lo.data.vertices),len(hi.data.vertices),'形变',len(z['names']))
