# 看一件或几件：-- 输出前缀 文件... [hide=2]
import sys; sys.path.insert(0,'G:/Firelily_game/model3d/clothes/tools'); from lib import *
a=args(); h=[int(x) for s in a if s.startswith('hide=') for x in s[5:].split(',')]; clear(); body(tuple(h)); ctx()
for f in a[1:]:
    if '=' in f: continue
    d=np.load(R+f'tmp/{f}.npz'); o=mesh(f,d['P'],d['F'])
    if sum(p.normal.x*p.center.x+p.normal.y*(p.center.y+.02) for p in o.data.polygons)<0: o.data.flip_normals()
    w=o.modifiers.new('s','SUBSURF'); w.levels=w.render_levels=1; w.boundary_smooth='PRESERVE_CORNERS'
    if 'band' not in f: w=o.modifiers.new('t','SOLIDIFY'); w.thickness=.0012; w.offset=-1
setup()
for i,(az,el) in enumerate(((0,0),(35,0),(90,0),(180,0),(0,25))): cam(az,el,(0,-.02,.90),.80,560,700,out=R+f'tmp/{a[0]}_{i}.png')
