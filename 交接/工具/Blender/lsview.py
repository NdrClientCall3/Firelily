import bpy
def w(c,d=0):
    print('L','  '*d,'[集合]',c.name,'隐藏' if c.hide_viewport else '')
    for o in c.objects: print('L','  '*d,'  -',o.name,o.type,len(o.data.vertices) if o.type=='MESH' else '','隐藏' if o.hide_viewport or o.hide_get() else '',[m.name for m in o.data.materials][:8] if o.type=='MESH' else '')
    for k in c.children: w(k,d+1)
w(bpy.context.scene.collection)
