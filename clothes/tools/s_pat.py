# step01-04 出图：前片、加密、后片和袖片、缝合边
import sys; sys.path.insert(0,'G:/Firelily_game/model3d/clothes/tools'); from lib import *; import pattern as pt
def go(n,parts,p,views,sew=False):
    clear(); body(()); V,F,S,ID=pt.build(p,parts); o=mesh('上衣裁片',V,F,S if sew else (),smooth=False,col=(.75,.6,.48,1) if n<3 else (.62,.62,.63,1))
    bpy.ops.wm.save_as_mainfile(filepath=R+f'steps/step{n:02d}.blend')
    wireobj(o,.0005); setup()
    for i,(a,e,c,h) in enumerate(views): cam(a,e,c,h,760,480,out=R+f'tmp/p{n}_{i}.png')
P=pt.PRM; lo=dict(P,NN=3,NS=3,NA=4,ND=4)
c=(0,-.03,1.12)
go(1,('F',),lo,[(0,0,c,.56)]); go(2,('F',),P,[(0,0,c,.56)])
go(3,('F','B','S'),P,[(0,0,c,.56),(35,10,c,.6),(-70,10,c,.6)]); go(4,('F','B','S'),P,[(0,0,c,.56),(-60,15,c,.6)],True)
