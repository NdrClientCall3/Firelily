# 单件检查图，不带身体：-- 裙名 安全裤名
import sys; sys.path.insert(0,'G:/Firelily_game/model3d/clothes/tools'); from lib import *; import skirt as sk
a=args()
def put(n,P,F,t=.0008):
    o=mesh(n,P,F); 
    if sum(p.normal.x*p.center.x+p.normal.y*(p.center.y+.03) for p in o.data.polygons)<0: o.data.flip_normals()
    w=o.modifiers.new('s','SUBSURF'); w.levels=w.render_levels=1; w.boundary_smooth='PRESERVE_CORNERS'; w=o.modifiers.new('t','SOLIDIFY'); w.thickness=t; w.offset=-1
d=np.load(R+f'tmp/{a[0]}_m.npz'); q=np.load(R+f'tmp/{a[1]}_m.npz'); c=(0,-.03,.79)
clear(); put('裙',d['P'],d['F']); P,F=sk.band(); put('腰头',P,F); setup()
for i,(az,el) in enumerate(((20,0),(20,-45))): cam(az,el,c,.44,560,520,out=R+f'tmp/solo_{i}.png')
clear(); put('安全裤',q['P'],q['F']); setup()
for i,(az,el) in enumerate(((0,0),(35,10),(180,0))): cam(az,el,(0,-.03,.81),.36,560,520,out=R+f'tmp/solo_{i+2}.png')
