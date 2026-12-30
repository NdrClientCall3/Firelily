import sys; sys.path.insert(0,'G:/Firelily_game/model3d/clothes/tools'); from lib import *; import skirt as sk
a=args(); n=a[0]; clear();                         # 只渲染裙子本身，不带身体
V,F,I=sk.build(); V0=V
if n!='sk0': V=np.load(R+f'tmp/{n}.npz')['P']
T=None; o=mesh('裙片',V,F); P,Fb=sk.band(); mesh('腰头',P,Fb)
def flipchk(o):
    m=o.data; s=sum(p.normal.x*p.center.x+p.normal.y*(p.center.y+.04) for p in m.polygons); 
    if s<0: m.flip_normals(); print('翻面',o.name)
flipchk(o); flipchk(bpy.data.objects['腰头']); w=o.modifiers.new('厚','SOLIDIFY'); w.thickness=.0008
setup(); c=(0,-.035,.79); h=.44
for i,(az,el) in enumerate(((0,0),(35,0),(90,0),(180,0),(0,25),(35,-10),(0,90),(20,-50))): cam(az,el,c,h,560,520,out=R+f'tmp/v_{n}_{i}.png')
