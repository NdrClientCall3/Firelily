import bpy,bmesh,numpy as np
bpy.ops.wm.open_mainfile(filepath='G:/Firelily_game/model3d/head/火莉莉_头.blend')
o=bpy.data.objects['头']
print('mw',o.matrix_world, [(m.type,getattr(m,'levels',None),getattr(m,'boundary_smooth',None),getattr(m,'merge_threshold',None)) for m in o.modifiers])
def loops(bm):
    B={e for e in bm.edges if e.is_boundary}; out=[]
    while B:
        s=[B.pop()]; c=set(s)
        while s:
            e=s.pop()
            for v in e.verts:
                for f in v.link_edges:
                    if f in B: B.discard(f); s.append(f); c.add(f)
        out.append(c)
    return out
bm=bmesh.new(); bm.from_mesh(o.data)
for c in loops(bm):
    vs={v for e in c for v in e.verts}; z=[v.co.z for v in vs]
    if min(z)<1.3 : print('raw',len(c),min(z),max(z))
    if max(z)<1.3:
        for v in sorted(vs,key=lambda v:v.co.y): 
            nb=[e.other_vert(v) for e in v.link_edges if not e.is_boundary]
            print(np.round(v.co[:],5),[tuple(np.round(n.co[:],5)) for n in nb])
# neck low raw verts
P=np.array([v.co[:] for v in o.data.vertices]); low=P[P[:,2]<1.36]; print('raw z<1.36 back',np.round(low[low[:,1]>-.03][np.argsort(low[low[:,1]>-.03][:,2])][:60],4))
bm=bmesh.new(); bm.from_object(o,bpy.context.evaluated_depsgraph_get())
for c in loops(bm):
    vs=[v for v in {v for e in c for v in e.verts}]; z=np.array([v.co[:] for v in vs])
    if z[:,2].max()<1.34: print('eval',len(c),z.min(0).round(4),z.max(0).round(4))
    if z[:,2].max()<1.34:
        a=sorted([v for v in vs if v.co.x>=-1e-6],key=lambda v:v.co.y)
        for v in a: 
            nb=[e.other_vert(v) for e in v.link_edges if not e.is_boundary]; print(np.round(v.co[:],5),[tuple(np.round((v.co-n.co).normalized()[:],3)) for n in nb],round((v.co-nb[0].co).length,5))
