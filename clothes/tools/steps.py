# 第一阶段分步存档和出图：-- 上衣模拟名 领模拟名 裙模拟名。每步 steps/stepNN.blend，图在 tmp/sNN_*.png
import sys; sys.path.insert(0,'G:/Firelily_game/model3d/clothes/tools'); from lib import *; import pattern as pt, skirt as sk
a=args(); sh,cl,ks=a[:3]; P=pt.auto(); C=(0,-.02,1.12); GREY=(.62,.62,.63,1); PINK=(.75,.6,.48,1)
def orient(o,c=(0,-.03)):
    if sum(p.normal.x*(p.center.x-c[0])+p.normal.y*(p.center.y-c[1])+(p.normal.z*.3) for p in o.data.polygons)<0: o.data.flip_normals()
def out(n,views,wire=None,sel=None):
    bpy.ops.wm.save_as_mainfile(filepath=R+f'steps/step{n:02d}.blend',copy=True)
    if wire: wireobj(wire,.0004)
    setup()
    for i,(az,el,c,h) in enumerate(views): cam(az,el,c,h,760,500,out=R+f'tmp/s{n:02d}_{i}.png')
def new(hide=()): clear(); body(hide)
def thick(o,t=.0012,sub=1,off=-1):
    orient(o)
    if sub: w=o.modifiers.new('细分','SUBSURF'); w.levels=w.render_levels=sub; w.boundary_smooth='PRESERVE_CORNERS'
    w=o.modifiers.new('厚度','SOLIDIFY'); w.thickness=t; w.offset=off; return o
lo=dict(P,NN=3,NS=3,NA=4,ND=4); F0=[(0,0,C,.5)]
new(); V,F,S,ID=pt.build(lo,('F',)); out(1,F0,mesh('前片',V,F,smooth=False,col=PINK))
new(); V,F,S,ID=pt.build(P,('F',)); out(2,F0,mesh('前片',V,F,smooth=False))
new(); V,F,S,ID=pt.build(P); out(3,F0+[(38,12,C,.55)],mesh('裁片',V,F,smooth=False))
new(); out(4,F0+[(-60,15,C,.55)],mesh('裁片和缝合边',V,F,S,smooth=False))
d=np.load(R+f'tmp/{sh}.npz'); m=np.load(R+f'tmp/{sh}_m.npz')
new((1,)); o=mesh('缝合后_零重力',d['mid'],d['F']); orient(o); out(5,F0+[(180,0,C,.5)])
new((1,)); o=mesh('下垂后',d['P'],d['F']); orient(o); out(6,F0+[(180,0,C,.5),(35,0,C,.5)])
new((1,)); ctx(); thick(mesh('上衣',m['P'],m['F'])); out(7,F0+[(180,0,C,.5),(35,0,C,.5)])
dk=np.load(R+f'tmp/{cl}_dk.npz'); thick(mesh('胸挡',dk['P'],dk['F'])); out(8,[(0,0,(0,-.02,1.18),.26),(30,5,(0,-.02,1.18),.26)])
bpy.ops.wm.open_mainfile(filepath=R+'steps/step08.blend'); c=np.load(R+f'tmp/{cl}.npz'); thick(mesh('水手领',c['P'],c['F']),.0014); out(9,[(0,0,(0,-.02,1.17),.34),(180,0,(0,-.02,1.17),.34),(35,10,(0,-.02,1.17),.34)])
V,F,I=sk.build(); w=I.shape[1]
new((1,)); E=np.stack([I[-1],np.roll(I[-1],-1)],1); E0=np.stack([I[0],np.roll(I[0],-1)],1); o=mesh('褶的平面',V[np.r_[I[0],I[-1]]],[],np.r_[np.stack([np.arange(w),np.roll(np.arange(w),-1)],1),w+np.stack([np.arange(w),np.roll(np.arange(w),-1)],1)]); out(10,[(0,89.9,(0,-.035,.8),.50)],o)
new((1,)); o=mesh('裙片',V,F); orient(o); out(11,[(0,0,(0,-.035,.79),.44),(35,20,(0,-.035,.79),.44)])
B,Fb=sk.band(); orient(mesh('腰头',B,Fb)); s=bpy.data.objects['裙片']; out(12,[(0,0,(0,-.035,.79),.44),(90,0,(0,-.035,.79),.44)])
new((1,)); k=np.load(R+f'tmp/{ks}.npz'); o=mesh('裙片',k['P'],k['F']); orient(o); w_=o.modifiers.new('厚度','SOLIDIFY'); w_.thickness=.0008; orient(mesh('腰头',B,Fb)); out(13,[(0,0,(0,-.035,.79),.44),(90,0,(0,-.035,.79),.44),(180,0,(0,-.035,.79),.44)])
