# 第 3 步（160–180 秒）：横着切一圈，删掉侧面，剩下的口整成 8 边圆肩口；侧面把肩口挪到底图肩的位置
import sys; sys.path.insert(0,'G:/Firelily_game/model3d/body2/steps'); from lib import *
b=Body('02')
b.cut([('N0','C0'),('N1','C1'),('N1o','C1o'),('N2o','C2o'),('N3o','C3o'),('N3','C3'),('N4','C4')],'M0 M1 M1o M2o M3o M3 M4',.47)
bmesh.ops.delete(b.bm,geom=[f for f in b.v('M2o').link_faces],context='FACES'); 
if [v for v in b.bm.verts if v[b.L]==b'M2o']: b.bm.verts.remove(b.v('M2o'))
H='N2o N1o M1o C1o C2o C3o M3o N3o'                                              # 肩口一圈 8 点，从顶上往前转
b.ellipse(H,(-.004,1.182),.036,.036,90,axes=(1,2))                                # LoopTools Circle，圆心就是底图上肩的圆
for n in H.split(): v=b.v(n); v.co.x=.084+(1.182-v.co.z)*.10                         # 口面上沿往里收，跟着溜肩
b.save('03')
shots(b,'03',{'侧':(90,0,(0,0,1.20),.50,.30,1200),'斜':(-40,12,(0,0,1.20),.50,.30,1200),'正':(0,0,(0,0,1.18),.70,.42,1200),'侧全':(90,0,(0,0,1.18),.70,.42,1200)})
