import bpy,numpy as np
bpy.ops.wm.open_mainfile(filepath='G:/Firelily_game/model3d/clothes/shoes2/鞋袜.blend')
def comps(m):
    n=len(m.vertices); p=list(range(n))
    def f(i):
        while p[i]!=i: p[i]=p[p[i]]; i=p[i]
        return i
    for e in m.edges: a,b=f(e.vertices[0]),f(e.vertices[1]); p[a]=b
    return np.array([f(i) for i in range(n)])
for k in('鞋_L','鞋_细线_L','袜_L'):
    o=bpy.data.objects[k]; m=o.data; v=np.array([x.co[:] for x in m.vertices]); c=comps(m); print(k,dict(o.items()).keys())
    at=m.attributes.get('part'); pt=np.array([a.value for a in at.data]) if at else None; print('  part',at.domain if at else None,None if pt is None else np.unique(pt,return_counts=True)); fm=np.array([p.material_index for p in m.polygons]); fc=c[[p.vertices[0] for p in m.polygons]]
    for u in np.unique(c): q=v[c==u]; print('  片',(c==u).sum(),'面',(fc==u).sum(),'材',np.unique(fm[fc==u]),q.min(0).round(3),q.max(0).round(3), '' if pt is None else np.unique(pt[c==u] if len(pt)==len(v) else pt[fc==u]))
