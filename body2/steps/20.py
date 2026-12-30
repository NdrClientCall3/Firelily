# 第 20 步（764–832 秒）：指缝理顺；每个指根的掌骨头切出小方块，轻轻抬一点；虎口拉薄；掌心、拇指再抓一遍
import sys; sys.path.insert(0,'G:/Firelily_game/model3d/body2/steps'); from hand import *
b=Body('19'); h=Hand('+','手'); g=h.grab
def square(n,t,up,up2):
    """K：绕着一个点切一个小方块（四条边各切一点，四个面各加一个角点），抬起中心"""
    v=h.v(n); F=list(v.link_faces); assert len(F)==4 and all(len(f.verts)==4 for f in F); E=list(v.link_edges); far={f:[q for q in f.verts if q is not v and not any(e.other_vert(v) is q for e in E)][0] for f in F}; mid={}
    for k,e in enumerate(E): o=e.other_vert(v); _,m=bmesh.utils.edge_split(e,v,t); h.name(m,'k%s%d'%(n,k)); mid[m]=1
    nw=[]
    for k,f in enumerate(F):
        lp=[q for q in f.verts]; i=lp.index(v); lp=lp[i:]+lp[:i]; a,z=lp[1],lp[-1]; assert a in mid and z in mid; o=h.bm.verts.new(v.co+(a.co-v.co)*.88+(z.co-v.co)*.88); h.name(o,'k%sc%d'%(n,k)); nw.append(o); j=lp.index(far[f]); h.bm.faces.remove(f)
        h.bm.faces.new([v,a,o,z]); h.bm.faces.new([a]+lp[2:j+1]+[o]); h.bm.faces.new([o]+lp[j:-1]+[z])
    v.co.z+=up
    for q in list(mid)+nw: q.co.z+=up2
for q in 'ABC':                                                                 # 764 秒：指缝，从背面往掌侧斜下去
    h.move('w%s2'%q,(-.0014,0,-.0014)); h.move('w%s3'%q,(.0008,0,.0004)); h.move('w%s1'%q,(.0012,0,.0010))
shotsH('20',[b,h],{'顶':top(.625,-.004,.17,5000)})
for c,r,k in(((.612,-.030,1.180),.016,(.0030,-.0012,-.0004)),): g(c,k,r)          # 772 秒：虎口往外拉
g((.604,-.004,1.167),(0,0,.0030),.012)                                         # 796 秒：掌心和拇指根之间的凹
for n,u in(('Ea',1.),('Eb',1.15),('E81',1.),('Ew',.9)): square(n,.42,.0020*u,.0010*u)                 # 804–812 秒：掌骨头
for y in(-.0165,.0015,.0170): g((.627,y,1.196),(0,0,-.0007),.006)                 # 两个掌骨头之间低一点
g((.612,-.0305,1.187),(0,.0008,-.0016),.010); g((.611,-.0290,1.170),(.0006,.0010,.0016),.009)          # 828 秒：虎口上下两面往一起夹，成薄弧面
h.smooth((.612,-.031,1.179),.012,.25,1)
if __name__=='__main__':
    saveall('20',[b,h]); shotsH('20',[b,h],{'顶2':top(.625,-.004,.17,5000),'斜':(25,24,(.63,-.012,1.178),.15,.09,5500),'端':(78,24,(.63,-.002,1.186),.10,.06,8400),'虎口':(-60,50,(.625,-.02,1.178),.14,.084,6000),'掌':(-140,-30,(.62,0,1.178),.15,.09,5500),'顶全':top(.62,-.004,.20,4200),'侧全':front(.62,1.18,.20,4200)})
    shotsH('20',[b,h],{'细顶':top(.62,-.004,.20,4200),'细底':(0,-90,(.62,-.004,1.18),.20,.12,4200),'细侧':front(.62,1.18,.20,4200),'细端':(90,0,(.62,-.008,1.17),.13,.078,6400),'细指':(38,40,(.65,-.004,1.178),.12,.072,7000),'细虎口':(-30,20,(.62,-.02,1.178),.14,.084,6000)},sub=2,wire=False,arm=False)
