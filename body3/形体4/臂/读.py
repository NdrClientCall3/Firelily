import bpy,sys,numpy as np
a=sys.argv[sys.argv.index('--')+1:]; bpy.ops.wm.open_mainfile(filepath=a[0]); o=bpy.data.objects['头身']; me=o.data; P=np.array([v.co[:] for v in me.vertices]); F=[tuple(p.vertices) for p in me.polygons]; assert all(len(f)==4 for f in F); h=np.zeros(len(P)); gi=o.vertex_groups['handL'].index
for v in me.vertices:
    for g in v.groups:
        if g.group==gi: h[v.index]=g.weight
W=np.zeros((len(P),len(o.vertex_groups)))
for v in me.vertices:
    for g in v.groups: W[v.index,g.group]=g.weight
L={x.name:np.array([(x.matrix_world@v.co)[:] for v in x.data.vertices]) for x in bpy.data.objects if x.name.startswith('手_细线')}
np.savez(a[1],P=P,F=np.array(F),mi=np.array([p.material_index for p in me.polygons]),hand=h,W=W,vg=[g.name for g in o.vertex_groups],细线=L['手_细线_L'])
