import bpy,sys,collections
for p in sys.argv[sys.argv.index('--')+1:]:
    bpy.ops.wm.open_mainfile(filepath=p,use_scripts=False)
    for o in bpy.data.objects:
        if o.type!='MESH': continue
        m=o.data; c=collections.Counter(len(f.vertices) for f in m.polygons)
        val=collections.Counter(); ec=collections.Counter()
        for f in m.polygons:
            for k in f.edge_keys: ec[k]+=1
        bd={v for k,n in ec.items() if n==1 for v in k}
        for e in m.edges:
            for v in e.vertices: val[v]+=1
        inner=collections.Counter(val[v.index] for v in m.vertices if v.index not in bd)
        cx=[v.co.x for v in m.vertices]
        print('CHK',p.split('/')[-1],o.name,'verts',len(m.vertices),'faces',dict(c),'mods',[x.type for x in o.modifiers],'border_v',len(bd),'nonmanifold',sum(n>2 for n in ec.values()),'valence',dict(sorted(inner.items())),'x',round(min(cx),3),round(max(cx),3))
