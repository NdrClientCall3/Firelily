# 一键穿上：左脚搬到身体，镜像出右脚，藏掉袜子里的脚。
# blender -b --factory-startup --python 穿到身体.py -- 身体.blend 输出.blend
# 按踝口中心对位（身体换了新脚也能直接重跑）。不改身体网格，只加一个顶点组"鞋袜遮"和一个遮罩修改器。
import bpy,numpy as np,sys,os
H=os.path.dirname(os.path.abspath(__file__)); a=sys.argv[sys.argv.index('--')+1:]; src,dst=[os.path.abspath(x) for x in a[:2]]
assert src!=dst,'输出别盖掉身体原文件'
bpy.ops.wm.open_mainfile(filepath=src); D=bpy.data; col=bpy.context.scene.collection; body=D.objects['头身']
for n in('鞋','袜','鞋_细线'):
    for s in 'LR':
        o=D.objects.get(n+'_'+s)
        if o: D.objects.remove(o)
if body.modifiers.get('鞋袜遮'): body.modifiers.remove(body.modifiers['鞋袜遮'])
with D.libraries.load(H+'/鞋袜.blend') as (f,t): t.objects=['鞋_L','袜_L','鞋_细线_L']
new=list(t.objects); c0=np.array(new[0]['踝中心'])
# 身体左踝在同一高度的切面中心
m=body.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); P=np.empty(len(m.vertices)*3); m.vertices.foreach_get('co',P); P=P.reshape(-1,3); E=np.empty(len(m.edges)*2,int); m.edges.foreach_get('vertices',E); E=E.reshape(-1,2)
p,q=P[E[:,0]],P[E[:,1]]; k=((p[:,2]-c0[2])*(q[:,2]-c0[2])<0)&(p[:,0]>0)&(p[:,0]<.2); t_=(c0[2]-p[k,2])/(q[k,2]-p[k,2]); x=p[k]+t_[:,None]*(q[k]-p[k]); mv=.5*(x.min(0)+x.max(0))-c0; mv[2]=0; print('搬动(毫米)',(mv*1000).round(2))
top=0
for o in new:
    col.objects.link(o); v=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',v); v=v.reshape(-1,3)+mv; o.data.vertices.foreach_set('co',v.ravel()); o.data.update(); 
    if o.name.startswith('袜'): top=v[:,2].max()
    r=o.copy(); r.data=o.data.copy(); r.name=o.name.replace('_L','_R'); r.data.name=r.name; col.objects.link(r); v[:,0]*=-1; r.data.vertices.foreach_set('co',v.ravel()); r.data.flip_normals(); r.data.update()
g=body.vertex_groups.get('鞋袜遮') or body.vertex_groups.new(name='鞋袜遮'); g.remove(range(len(body.data.vertices))); g.add([v.index for v in body.data.vertices if v.co.z<top-.011],1,'REPLACE')
md=body.modifiers.new('鞋袜遮','MASK'); md.vertex_group='鞋袜遮'; md.invert_vertex_group=True; md.threshold=.5
for s in 'LR':
    o=D.objects.get('脚_细线_'+s)
    if o: o.hide_render=True; o.hide_set(True)
bpy.context.scene['鞋底离脚底']=.01205
bpy.ops.wm.save_as_mainfile(filepath=dst,compress=True); print('存',dst,'；站地时整体抬高 12.05 毫米')
