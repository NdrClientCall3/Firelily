import bpy
objs=[o for o in bpy.data.objects if o.type=='MESH' and not o.name.startswith(('rigid','mmd'))]
for o in objs:
    if len(o.data.vertices)<200: continue
    sk=o.data.shape_keys
    print('OBJ',o.name,len(o.data.vertices),'| mods',[(m.name,m.type,getattr(getattr(m,'node_group',None),'name','')) for m in o.modifiers],'| mats',[s.material.name for s in o.material_slots if s.material][:20],'| cons',[c.type for c in o.constraints])
    if sk: print('  KEYS',len(sk.key_blocks),'非零',[(k.name,round(k.value,2)) for k in sk.key_blocks[1:] if abs(k.value)>1e-4],'| 驱动',[(d.data_path,[ (v.type,[t.id.name if t.id else None for t in v.targets]) for v in d.driver.variables],d.driver.expression) for d in (sk.animation_data.drivers if sk.animation_data else [])][:12])
print('全部驱动:')
for col in ('objects','materials','node_groups','armatures','meshes','shape_keys','cameras','lights','scenes'):
    for x in getattr(bpy.data,col):
        for h in (x,getattr(x,'node_tree',None)):
            ad=getattr(h,'animation_data',None) if h else None
            for d in (ad.drivers if ad else []): print('  DRV',col,x.name,d.data_path,[(v.type,[(t.id.name if t.id else None,t.data_path,t.bone_target) for t in v.targets]) for v in d.driver.variables],d.driver.expression)
print('骨骼约束指向相机/跟踪:')
for o in bpy.data.objects:
    if o.type=='ARMATURE':
        for b in o.pose.bones:
            for c in b.constraints:
                if c.type in('TRACK_TO','DAMPED_TRACK','LOCKED_TRACK','COPY_ROTATION','CHILD_OF'): print('  ',o.name,b.name,c.type,getattr(c,'target',None) and c.target.name,getattr(c,'subtarget',''),round(c.influence,2))
print('用到镜头方向的节点:')
def walk(nt,tag):
    for n in nt.nodes:
        if n.type in('CAMERA','NEW_GEOMETRY','FRESNEL','LAYER_WEIGHT','VECT_TRANSFORM','TEX_COORD','DISPLACEMENT','VECTOR_DISPLACEMENT','LIGHT_PATH','OBJECT_INFO'):
            used=[s.name for s in n.outputs if s.is_linked]
            if used: print('  ',tag,n.type,used,getattr(n,'convert_from','')+'>'+getattr(n,'convert_to','') if n.type=='VECT_TRANSFORM' else '')
for m in bpy.data.materials:
    if m.node_tree and m.users: walk(m.node_tree,'MAT '+m.name)
for g in bpy.data.node_groups: walk(g,'GRP '+g.type+' '+g.name)
