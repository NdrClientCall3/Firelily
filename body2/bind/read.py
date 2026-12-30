# 读静止形状（每次重读）：身体半边控制网和 Blender 细分结果、头副本，存 tmp/raw.npz、tmp/head.npz
import bpy,numpy as np,os
H=os.path.dirname(os.path.abspath(__file__)); B=os.path.dirname(H); OD=os.environ.get('FL_OUT',H); os.makedirs(OD+'/tmp',exist_ok=True)
def co(me): x=np.zeros(len(me.vertices)*3); me.vertices.foreach_get('co',x); return x.reshape(-1,3)
def quads(me): return np.array([list(p.vertices)+[-1]*(4-len(p.vertices)) for p in me.polygons])
SRC=os.environ.get('FL_SRC',B+'/火莉莉_身体_未绑定.blend'); HEAD=os.environ.get('FL_HEAD',B+'/火莉莉_头_收脖.blend')
bpy.ops.wm.open_mainfile(filepath=SRC); L=[o for o in bpy.data.objects if o.type=='MESH' and any(m and m.name=='nail' for m in o.data.materials)]; o=max(L,key=lambda o:len(o.data.vertices)); me=o.data
assert any(m.type=='MIRROR' for m in o.modifiers),'要半边网格加镜像修改器'; assert all(len(p.vertices)==4 for p in me.polygons),'要全四边面'; assert np.allclose(np.array(o.matrix_world),np.eye(4),atol=1e-6),'物体变换要先应用'
if me.shape_keys: print('注意：物体带形变，只取基形')
s=next((m for m in o.modifiers if m.type=='SUBSURF'),None) or o.modifiers.new('细分','SUBSURF'); s.levels=s.render_levels=1; s.show_viewport=True; s.use_limit_surface=True; s.boundary_smooth='ALL'; o.hide_viewport=False; o.hide_set(False); bpy.context.view_layer.update()
at=me.attributes.get('n'); n=[a.value for a in at.data] if at and at.data_type=='STRING' else ['']*len(me.vertices); n=[x.decode() if isinstance(x,bytes) else str(x) for x in n]
ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
np.savez(OD+'/tmp/raw.npz',P=co(me),n=np.array(n),F=quads(me),mat=np.array([p.material_index for p in me.polygons]),mats=np.array([m.name for m in me.materials]),hi=co(ev),src=np.array([SRC,o.name]))
print('身体',o.name,'半边点',len(n),'面',len(me.polygons),SRC)
bpy.ops.wm.open_mainfile(filepath=HEAD); V=[];F=[];M=[];names=[]; off=0; SB=[]; G=[]
for o in bpy.data.objects:
    if o.type!='MESH' or o.hide_render or '描边' in o.name or '遮片' in o.name or '备份' in o.name: continue
    if o.data.shape_keys:
        for k in o.data.shape_keys.key_blocks[1:]: k.value=0
    for m in o.modifiers:
        if m.type=='SUBSURF': m.levels=min(m.levels,2)
    bpy.context.view_layer.update(); ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; P=co(ev); q=quads(ev)
    mi=np.array([p.material_index for p in ev.polygons]); mn=[m.name for m in o.data.materials]
    for m in mn:
        if m not in names: names.append(m)
    M.append(np.array([names.index(mn[i]) for i in mi])); V.append(P); F.append(np.where(q<0,-1,q+off)); off+=len(P); G.append(np.full(len(P),o.name=='头'))
np.savez(OD+'/tmp/head.npz',P=np.concatenate(V),F=np.concatenate(F),mat=np.concatenate(M),mats=np.array(names),ishead=np.concatenate(G)); print('头 点',off)
