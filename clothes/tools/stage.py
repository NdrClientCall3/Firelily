# 整身灰模：-- 输出前缀 上衣 领 裙 [save=路径]
import sys; sys.path.insert(0,'G:/Firelily_game/model3d/clothes/tools'); from lib import *; import skirt as sk
a=args(); out,sh,cl,ks=a[:4]; clear(); body((1,8) if any(s.startswith('feet=') for s in a) else (1,)); ctx()
def orient(o,c=(0,-.03)):
    if sum(p.normal.x*(p.center.x-c[0])+p.normal.y*(p.center.y-c[1])+(p.normal.z*.3) for p in o.data.polygons)<0: o.data.flip_normals()
def put(n,f,th=.0012,sub=1,col=(.62,.62,.63,1)):
    d=np.load(R+f'tmp/{f}.npz'); o=mesh(n,d['P'],d['F'],col=col); orient(o)
    if sub: w=o.modifiers.new('s','SUBSURF'); w.levels=w.render_levels=sub; w.boundary_smooth='PRESERVE_CORNERS'
    w=o.modifiers.new('厚','SOLIDIFY'); w.thickness=th; w.offset=-1; return o
if sh!='-': put('上衣',sh+'_m')
if cl!='-': put('领',cl,.0014); put('胸挡',cl+'_dk')
if 'nobow' not in a and sh!='-':
    import bow; M=np.load(R+f'tmp/{sh}_m.npz'); tt=mesh('tmp',M['P'],M['F']); T=tree(tt); sf=frontsurf(T); bpy.data.objects.remove(tt)
    for n,(P,F) in bow.build(sf).items():
        o=mesh('蝴蝶结_'+n,P,F,col=(.16,.27,.52,1) if 'color' in a else (.52,.54,.60,1)); w=o.modifiers.new('s','SUBSURF'); w.levels=w.render_levels=2; w.boundary_smooth='PRESERVE_CORNERS'
        if '带' in n: w=o.modifiers.new('厚','SOLIDIFY'); w.thickness=.0012; w.offset=0
if ks!='-': put('裙片',ks,.0008,0); P,F=sk.band(); orient(mesh('腰头',P,F))
for s in a:
    if s.startswith('feet='):
        d=np.load(R+f'tmp/{s[5:]}.npz')
        for k in('sock','shoe','strap'):
            for sx in(1,-1): q=mesh({'sock':'袜','shoe':'鞋','strap':'鞋带'}[k]+('L' if sx>0 else 'R'),d[k+'V']*(sx,1,1),d[k+'F'] if sx>0 else d[k+'F'][:,::-1]); w=q.modifiers.new('s','SUBSURF'); w.levels=w.render_levels=2
    if s.startswith('save='): bpy.ops.wm.save_as_mainfile(filepath=s[5:])
setup(); V=[(0,0),(31,0),(90,0),(192,0)] if 'full' in a else []
for i,(az,el) in enumerate(V): cam(az,el,(0,-.03 if az!=90 else -.03,.79),1.707,600,1290,out=out+f'_{i}.png')
if 'near' in a:
    for i,(az,el,c,h) in enumerate([(0,0,(0,0,1.10),.42),(33,0,(0,-.03,1.10),.42),(90,0,(0,-.03,1.10),.42),(192,0,(0,0,1.10),.42),(0,25,(0,-.03,1.10),.42),(40,-10,(0,-.03,1.05),.42),(180,25,(0,-.03,1.12),.42),(55,20,(.0,-.03,1.12),.42)]): cam(az,el,c,h,640,640,out=out+f'_n{i}.png')
