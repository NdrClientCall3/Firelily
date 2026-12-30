# 验成品：骨架在 Blender 里弯出来和 numpy 一致；每点骨数；四边面；属性；左右对称；截一张换水手服时露出的脖子胸口
import bpy,numpy as np,math; from mathutils import Matrix,Vector
H='G:/Firelily_game/model3d/body/'; bpy.ops.wm.open_mainfile(filepath=H+'火莉莉_素体.blend'); d=np.load(H+'tmp/final.npz'); ao=bpy.data.objects['骨架']
for n in('素体','素体_正式'):
    o=bpy.data.objects[n]; me=o.data; bones={b.name for b in ao.data.bones}; gi={g.index for g in o.vertex_groups if g.name in bones}; c=[sum(g.group in gi and g.weight>0 for g in v.groups) for v in me.vertices]; s=[sum(g.weight for g in v.groups if g.group in gi) for v in me.vertices]
    P=np.array([v.co[:] for v in me.vertices]); M=P*[-1,1,1]; k={tuple(np.round(p,5)+0.) for p in P}; sym=np.mean([tuple(np.round(p,5)+0.) in k for p in M])
    pa=np.zeros(len(me.vertices),int); me.attributes['part'].data.foreach_get('value',pa); print(n,'面',len(me.polygons),'非四边',sum(len(p.vertices)!=4 for p in me.polygons),'每点最多骨',max(c),'最少',min(c),'权重和',round(min(s),4),round(max(s),4),'左右对应 %.4f'%sym,'材质',[m.name for m in me.materials],'属性',[a.name for a in me.attributes if a.name in('part','part_f','_ON','_PN','_SB','_BK')],'形变',[k_.name for k_ in me.shape_keys.key_blocks],'part',np.bincount(pa).tolist())
o=bpy.data.objects['素体_正式']; o.hide_viewport=False; pb=ao.pose.bones['farmL']; ax=Vector((-.888,0,-.46)).normalized(); h=pb.bone.head_local
pb.matrix=Matrix.Translation(h)@Matrix.Rotation(math.radians(90),4,ax)@Matrix.Translation(-h)@pb.bone.matrix_local; bpy.context.view_layer.update(); o.modifiers['隐藏胸口皮肤'].show_viewport=False
e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); Q=np.array([v.co[:] for v in e.vertices]); i=list(d['bones']).index('farmL'); BN=list(d['bones']); par=d['parent']; sub={i}
for j,p in enumerate(par):
    if int(p) in sub: sub.add(j)
w=d['W1'][:,sorted(sub)].sum(1)[:,None]; T=np.array(Matrix.Translation(h)@Matrix.Rotation(math.radians(90),4,ax)@Matrix.Translation(-h)); P1=d['P1']; L=P1*(1-w)+(np.c_[P1,np.ones(len(P1))]@T.T)[:,:3]*w; print('Blender 与直接计算最大差 mm',np.abs(Q-L).max()*1e3)
