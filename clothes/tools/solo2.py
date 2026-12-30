# 只看一件（不带身体）：-- 输出前缀 件...
import sys; sys.path.insert(0,'G:/Firelily_game/model3d/clothes/tools'); from lib import *
a=args(); clear(); Q=[]
for f in a[1:]:
    d=np.load(R+f'tmp/{f}.npz'); o=mesh(f,d['P'],d['F']); Q.append(d['P'])
    if sum(p.normal.x*p.center.x+p.normal.y*(p.center.y+.01) for p in o.data.polygons)<0: o.data.flip_normals()
    w=o.modifiers.new('s','SUBSURF'); w.levels=w.render_levels=1; w.boundary_smooth='PRESERVE_CORNERS'
    if 'band' not in f: w=o.modifiers.new('t','SOLIDIFY'); w.thickness=.0014; w.offset=-1
P=np.concatenate(Q); c=(P.min(0)+P.max(0))/2; h=np.ptp(P[:,2])*1.25; setup()
for i,(az,el) in enumerate(((0,8),(40,18),(90,5),(180,8))): cam(az,el,c,h,560,560,out=R+f'tmp/{a[0]}_{i}.png')
