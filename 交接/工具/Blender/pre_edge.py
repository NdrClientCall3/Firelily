import bpy,numpy as np,sys
o=bpy.data.objects['宵宫_mesh']; O=sys.argv[-1]
for m in o.data.materials:
    if m and 'edge' in m.name:
        print('EDGE',m.name,m.use_backface_culling,[(n.name,n.type,[tuple(round(float(x),3) for x in i.default_value) if hasattr(i.default_value,'__len__') else i.default_value for i in n.inputs if hasattr(i,'default_value')][:4]) for n in m.node_tree.nodes])
me=o.data; mats=[m.name if m else '' for m in me.materials]
for g in ('mmd_edge_scale','mmd_edge_preview'):
    gi=o.vertex_groups[g].index; w=np.array([next((x.weight for x in v.groups if x.group==gi),0) for v in me.vertices])
    for i,n in enumerate(mats):
        vs=list({v for p in me.polygons if p.material_index==i for v in p.vertices})
        if vs: print('W',g,n,len(vs),np.percentile(w[vs],[0,10,50,90,100]).round(3))
for g in bpy.data.node_groups:
    for n in g.nodes:
        if n.type=='VALTORGB': print('RAMP',g.name,n.name,n.color_ramp.interpolation,[(round(e.position,3),tuple(round(c,2) for c in e.color)) for e in n.color_ramp.elements])
        if n.type=='CURVE_RGB': print('CURVE',g.name,n.name,[[tuple(round(c,3) for c in p.location) for p in c.points] for c in n.mapping.curves])
    if g.animation_data:
        for f in g.animation_data.drivers: print('DRV',g.name,f.data_path,f.array_index,f.driver.expression,[(v.targets[0].id and v.targets[0].id.name,v.targets[0].transform_type) for v in f.driver.variables])
for l in bpy.data.lights: print('LIGHT',l.name,l.type,l.energy,tuple(l.color),getattr(l,'use_shadow',None))
print('WORLD',bpy.context.scene.world and [(n.name,n.type) for n in bpy.context.scene.world.node_tree.nodes])
for n in ('Avatar_Girl_Bow_Yoimiya_Tex_Hair_Lightmap.tga','Avatar_Girl_Bow_Yoimiya_Tex_Hair_Shadow_Ramp.tga','matcapout.tga.001','hair_s.bmp.001','Avatar_Girl_Bow_Yoimiya_Tex_Body_Lightmap.tga'):
    im=bpy.data.images[n]; im.filepath_raw=O+'/'+n.split('.')[0]+'.png'; im.file_format='PNG'; im.save()
