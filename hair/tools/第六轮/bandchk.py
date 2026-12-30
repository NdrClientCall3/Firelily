# 头带下沿有没有被头发埋住：下沿外棱每点往外看，附近有没有刘海盖在外面；再算刘海在带子里面时离带面多少
import bpy,numpy as np; from mathutils import Vector; from mathutils.bvhtree import BVHTree
C=bpy.data.collections['头发'].objects; V=np.array([v.co[:] for v in C['头带'].data.vertices]).reshape(-1,8,3); n=len(V)
F=[o for o in C if o.name.startswith('刘海')]; B={o.name:BVHTree.FromPolygons([v.co for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons]) for o in F}
bad=[];gap=[]
for i in range(n):
    a=V[i,5]; e=V[i,4]; ph=np.degrees(np.arctan2(a[0],-a[1]-.07))
    if abs(V[i,0][0])>.092: continue
    nn=np.cross(V[min(i+1,n-1),4]-V[max(i-1,0),4],V[i,5]-V[i,0]); nn/=np.linalg.norm(nn); nn*=np.sign(nn@np.array([a[0],a[1]+.05,.02]))
    for t in (0,.33,.66,1):
        p=V[i,3]*(1-t)+e*t if t<1 else a
        for k,b in B.items():
            h=b.ray_cast(Vector(p+nn*.03),Vector(-nn),.045)
            if h[0]:
                d=(.03-h[3])*1000                      # 正=头发在带面外
                (bad if d>-.05 else gap).append((round(float(d),2),i,t,k))
print('CHK 头带',n,'截面，头发露到带面外的点',len(bad),sorted(bad,reverse=True)[:6],'| 压在里面最浅 mm',max((g[0] for g in gap),default=None))
