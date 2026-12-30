# blender -b --factory-startup --python final.py ：写 火莉莉_素体.blend
import bpy,numpy as np,os
H='G:/Firelily_game/model3d/body/'; d=np.load(H+'tmp/final.npz'); bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; BN=[str(b) for b in d['bones']]
l=lambda v:v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4
M=[]
for n,h in(('skin','FCE6D6'),('basetop','FAFAF8'),('baseshorts','FAFAF8')): m=bpy.data.materials.new(n); m.diffuse_color=tuple(l(int(h[i:i+2],16)/255) for i in(0,2,4))+(1,); M.append(m)
ar=bpy.data.armatures.new('骨架'); ao=bpy.data.objects.new('骨架',ar); sc.collection.objects.link(ao); bpy.context.view_layer.objects.active=ao; bpy.ops.object.mode_set(mode='EDIT')
for i,b in enumerate(BN):
    e=ar.edit_bones.new(b); e.head=d['head'][i]; e.tail=d['tail'][i]; e.use_deform=not b.startswith(('skirt','bow','root'))
    if d['parent'][i]>=0: e.parent=ar.edit_bones[BN[int(d['parent'][i])]]
bpy.ops.object.mode_set(mode='OBJECT'); ar.display_type='STICK'; ao.show_in_front=True
def body(nm,q,sub):
    P,F,W=d['P'+q],d['F'+q],d['W'+q]; me=bpy.data.meshes.new(nm); me.from_pydata(P.tolist(),[],F.tolist()); me.update(); [me.materials.append(m) for m in M]
    me.polygons.foreach_set('material_index',d['mf'+q].astype(np.int32)); me.polygons.foreach_set('use_smooth',np.ones(len(F),bool))
    def at(n,t,dom,v,k): x=me.attributes.new(n,t,dom); x.data.foreach_set(k,v)
    at('part','INT','POINT',d['pp'+q].astype(np.int32),'value'); at('part_f','INT','FACE',d['pf'+q].astype(np.int32),'value'); at('_ON','FLOAT_VECTOR','POINT',d['ON'+q].astype(np.float32).ravel(),'vector'); at('_PN','FLOAT_VECTOR','POINT',d['PN'+q].astype(np.float32).ravel(),'vector'); at('_SB','FLOAT','POINT',d['SB'+q].astype(np.float32),'value'); at('_BK','FLOAT','POINT',d['BK'+q].astype(np.float32),'value')
    o=bpy.data.objects.new(nm,me); sc.collection.objects.link(o); o.parent=ao
    for i,b in enumerate(BN):
        v=np.where(W[:,i]>0)[0]
        if len(v): g=o.vertex_groups.new(name=b); [g.add([int(x)],float(W[x,i]),'REPLACE') for x in v]
    g=o.vertex_groups.new(name='隐藏_10'); F10=F[d['pf'+q]==10]; only=np.setdiff1d(np.unique(F10),np.unique(F[d['pf'+q]!=10])); g.add([int(x) for x in only],1.,'REPLACE')
    o.shape_key_add(name='基础',from_mix=False)
    for k in d['keys']: kb=o.shape_key_add(name=str(k),from_mix=False); kb.data.foreach_set('co',(P+d['K%s_%s'%(q,k)]).astype(np.float32).ravel()); kb.value=0; kb.slider_max=1.1
    m=o.modifiers.new('隐藏胸口皮肤','MASK'); m.vertex_group='隐藏_10'; m.invert_vertex_group=True
    m=o.modifiers.new('骨架','ARMATURE'); m.object=ao
    if sub: m=o.modifiers.new('细分','SUBSURF'); m.levels=m.render_levels=1; m.boundary_smooth='ALL'
    return o
a=body('素体','0',True); b=body('素体_正式','1',False); b.hide_render=True; b.hide_viewport=True
ml=bpy.data.materials.new('mline'); ml.diffuse_color=tuple(l(int('5B3423'[i:i+2],16)/255) for i in(0,2,4))+(1,); me=bpy.data.meshes.new('膝后线'); me.from_pydata(d['Pk'].tolist(),[],d['Fk'].tolist()); me.update(); me.materials.append(ml); ko=bpy.data.objects.new('膝后线',me); sc.collection.objects.link(ko); ko.parent=ao; x=me.attributes.new('part','INT','POINT'); x.data.foreach_set('value',np.full(len(d['Pk']),6,np.int32))
for i,n in enumerate(BN):
    v=np.where(d['Wk'][:,i]>0)[0]
    if len(v): g=ko.vertex_groups.new(name=n); [g.add([int(x)],float(d['Wk'][x,i]),'REPLACE') for x in v]
m=ko.modifiers.new('骨架','ARMATURE'); m.object=ao
bpy.ops.wm.save_as_mainfile(filepath=H+'火莉莉_素体.blend',compress=True)
dg=bpy.context.evaluated_depsgraph_get(); e=a.evaluated_get(dg).to_mesh(); print('细分后面数',len(e.polygons),'点',len(e.vertices),'骨',len(ar.bones))
