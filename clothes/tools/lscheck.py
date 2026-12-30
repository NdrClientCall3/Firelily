import bpy,sys
bpy.ops.wm.open_mainfile(filepath=sys.argv[-1]); T={}
for o in sorted(bpy.data.objects,key=lambda o:o.name):
    if o.type!='MESH': continue
    m=o.data; m.calc_loop_triangles(); print('物',o.name,'wear',o.get('wear'),'面',len(m.polygons),'三角',len(m.loop_triangles),'改',[(x.type,getattr(x,'render_levels','')) for x in o.modifiers],'集合',[c.name for c in o.users_collection],'键',len(m.shape_keys.key_blocks)-1 if m.shape_keys else 0,'hide',o.hide_render)
