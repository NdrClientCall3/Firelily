import bpy,numpy as np
bpy.ops.wm.open_mainfile(filepath='G:/Firelily_game/model3d/clothes/shoes2/鞋袜.blend')
for o in bpy.data.objects:
    if o.type!='MESH': print(o.name,o.type,o.hide_render); continue
    m=o.data; v=np.array([(o.matrix_world@x.co)[:] for x in m.vertices]); c=np.bincount([len(p.vertices) for p in m.polygons]); print(o.name,len(v),len(m.polygons),'边数',c.tolist(),[x.name for x in m.materials if x],[(q.type,getattr(q,'levels',None),getattr(q,'thickness',None)) for q in o.modifiers],'隐藏',o.hide_render,v.min(0).round(4),v.max(0).round(4),[(a.name,a.domain,a.data_type) for a in m.color_attributes],[a.name for a in m.attributes if not a.name.startswith('.')],[g.name for g in o.vertex_groups],o.parent)
    if m.color_attributes:
        a=m.color_attributes[0]; q=np.array([x.color[:3] for x in a.data]).round(3); print('  Col',np.unique(q,axis=0,return_counts=True))
