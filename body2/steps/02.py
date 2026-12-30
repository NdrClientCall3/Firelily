# 第 2 步（148–156 秒）：脖子圈往下挤一次到胸；两侧的面往外挤，正面成梯形；侧面把底边前后对到底图斜线
import sys; sys.path.insert(0,'G:/Firelily_game/model3d/body2/steps'); from lib import *
b=Body('01'); Z=1.105                                                            # 胸底：比腋下略低
b.extrude_ring('N0 N1 N2 N3 N4','C0 C1 C2 C3 C4'); b.flat('C0 C1 C2 C3 C4',2,Z)          # E 往下
# 侧面（156 秒）：底边前后拉到底图的胸和背
b.move('C0',(0,-.083-b.v('C0').co.y,0)); b.move('C1',(.004,-.078-b.v('C1').co.y,0)); b.move('C4',(0,.056-b.v('C4').co.y,0)); b.move('C3',(.004,.052-b.v('C3').co.y,0)); b.move('C2',(0,-.010-b.v('C2').co.y,0))
# 152 秒：选中两侧各两个面，沿法线往外挤（E），挤出肩的宽度
fs=[b.fc('N1 N2 C2 C1'),b.fc('N2 N3 C3 C2')]; src=b.vs('N1 N2 N3 C1 C2 C3'); pos={n:b.v(n).co.copy() for n in 'N1 N2 N3 C1 C2 C3'.split()}
r=bmesh.ops.extrude_face_region(b.bm,geom=fs); nv=[g for g in r['geom'] if isinstance(g,bmesh.types.BMVert)]
bmesh.ops.delete(b.bm,geom=[f for f in fs if f.is_valid],context='FACES_ONLY')                       # 原位置的面在里面，去掉
for n,p in pos.items(): v=min(nv,key=lambda q:(q.co-p).length); b.name(v,n+'o')
for n in 'N1o N2o N3o'.split(): b.v(n).co.x=.080                                                    # 上窄下宽的梯形
for n in 'C1o C2o C3o'.split(): b.v(n).co.x=.088
b.save('02')
shots(b,'02',{'正':(0,0,(0,0,1.20),.50,.30,1200),'侧':(90,0,(0,0,1.20),.50,.30,1200)}); shots(b,'02',{'正全':(0,0,(0,0,1.18),.70,.42,1200),'侧全':(90,0,(0,0,1.18),.70,.42,1200)})
