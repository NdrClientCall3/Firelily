import bpy,sys
p=sys.argv[sys.argv.index('--')+1]
bpy.ops.wm.open_mainfile(filepath=p,load_ui=False,use_scripts=False)
D=bpy.data
print('VER',D.version, 'engine',[ (s.name,s.render.engine,s.view_settings.view_transform,s.view_settings.look) for s in D.scenes])
for t in D.texts: print('TEXT',t.name,len(t.lines))
for o in D.objects:
    print('OBJ',o.type,o.name,'verts',len(o.data.vertices) if o.type=='MESH' else '', 'mats',[m.name if m else None for m in getattr(o.data,'materials',[])] if o.type=='MESH' else '', 'mods',[(m.type,m.name,m.node_group.name if m.type=='NODES' and m.node_group else '') for m in o.modifiers],'uv',[u.name for u in o.data.uv_layers] if o.type=='MESH' else '','vg',len(o.vertex_groups), 'sk',len(o.data.shape_keys.key_blocks) if o.type=='MESH' and o.data.shape_keys else 0,'col',[c.name for c in o.data.color_attributes] if o.type=='MESH' else '')
for m in D.materials: print('MAT',m.name,m.users,len(m.node_tree.nodes) if m.node_tree else 0)
for g in D.node_groups: print('NG',g.type,g.name,g.users,len(g.nodes))
for i in D.images: print('IMG',i.name,tuple(i.size),i.packed_file is not None,i.filepath,i.colorspace_settings.name)
for s in D.scenes: print('COMP',s.name,s.use_nodes, len(s.node_tree.nodes) if getattr(s,'node_tree',None) else 0)
