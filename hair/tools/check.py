# 穿插和遮挡检查：blender -b w.blend --python check.py
import bpy,numpy as np; from mathutils import Vector; from mathutils.bvhtree import BVHTree
dg=bpy.context.evaluated_depsgraph_get(); h=bpy.data.objects['头']; bv=BVHTree.FromObject(h,dg)
tri=0; bad={}; fore=9
def inside(p):
    # 朝三个方向数交点
    v=0
    for d in ((.13,.21,.97),(.9,-.3,.31),(-.8,.5,.33)):
        d=Vector(d).normalized(); c=0; o=Vector(p)
        for _ in range(20):
            q=bv.ray_cast(o,d)
            if q[0] is None: break
            c+=1; o=q[0]+d*1e-5
        v+=c%2
    return v>=2
for o in bpy.data.collections['头发'].objects:
    me=o.data; tri+=sum(len(p.vertices)-2 for p in me.polygons); P=[v.co.copy() for v in me.vertices]; P+=[p.center.copy() for p in me.polygons]
    n=0;dm=0
    for p in P:
        if inside(p): n+=1; dm=max(dm,(bv.find_nearest(p)[0]-p).length)
    if n: bad[o.name]=(n,len(P),round(dm*1000,1))
    if '刘海' in o.name:
        for v in me.vertices:
            if v.co.z<1.52: fore=min(fore,(bv.find_nearest(v.co)[0]-v.co).length)
    nm=[p for p in me.polygons if len(p.vertices)>4]; assert not nm
    q=sum(len(p.vertices)==4 for p in me.polygons)
print('CHK 三角',tri,'片',len(bpy.data.collections['头发'].objects)); print('CHK 穿进头部(点数,总,最深mm)',{k.encode('unicode_escape').decode() if 0 else k:v for k,v in bad.items()}); print('CHK 刘海离额头最近 mm',round(fore*1000,1))
