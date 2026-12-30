import bpy,sys
for f in ('body3/火莉莉_身体_已绑定.blend','clothes/火莉莉_衣服_已绑定.blend','hair2/火莉莉_头发.blend'):
    bpy.ops.wm.open_mainfile(filepath='G:/Firelily_game/model3d/'+f)
    print('FILE',f)
    for o in bpy.data.objects:
        n=len(o.data.polygons) if o.type=='MESH' else ''
        print('OBJ',o.name,o.type,n,[c.name for c in o.users_collection],[m.name for m in (o.data.materials if o.type=='MESH' else []) if m][:12],[m.type for m in o.modifiers],o.get('wear'),o.hide_render)
