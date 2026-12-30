# 第 6 步（212–228 秒）：侧面把胯底前后对准；前后各加一条竖圈（绕过肩）；腿口整圆成 8 边；往下挤一小段大腿
import sys; sys.path.insert(0,'G:/Firelily_game/model3d/body2/steps'); from lib import *
b=Body('05')
# 212 秒：侧面，胯底整圈前后缩放，对到底图
b.scale('H0 H1 H1o H2o H3o H3 H4 K0 K1',(0,-.0115,.712),(1,.97,1)); b.flat('W4',1,.042); b.flat('W3',1,.038)
# 216 秒：竖着切一圈，从胯底往上过肩再到背后胯底
b.cut([('H1','H1o'),('W1','W1o'),('C1','C1o'),('M1','M1o'),('N1','N1o'),('N2','N2o'),('N3','N3o'),('M3','M3o'),('C3','C3o'),('W3','W3o'),('H3','H3o')],'AH AW AC AM AN SN BN BM BC BW BH')
if len([v for v in b.bm.verts if v[b.L]==b'AH']): pass
for n,d in dict(AW=-.007,AC=-.008,AM=-.004,BM=.004,BC=.006,BW=.006).items(): b.move(n,(0,d,0))                 # 新点往外顶一点，保持圆
# 220–224 秒：腿口整圆
leg=lambda p:'%s1 %s2 %s3 %s4 %s5 %s6 %s7 %s8'.replace('%s',p)
for a,c in zip('K1 H1 AH H1o H2o H3o BH H3'.split(),leg('T').split()): b.name(b.v(a),c)                          # T1 内侧，T3 前，T5 外侧，T7 后
b.ellipse(leg('T'),(.0635,-.0115),.0590,.0665,180); b.v('H0').co.y=-.0700; b.v('H4').co.y=.0480; b.v('K0').co.y=-.0115
# 228 秒：往下挤一小段大腿
b.extrude_ring(leg('T'),leg('U'),closed=True); b.flat(leg('U'),2,.655); b.ellipse(leg('U'),(.0660,-.0138),.0565,.0610,180)
b.save('06')
shots(b,'06',{'侧':(90,0,(0,0,.86),.65,.39,1000),'正':(0,0,(0,0,1.0),.80,.48,900),'正胯':(0,0,(0,0,.76),.50,.30,1200)},head=False); shots(b,'06',{'底':(0,-90,(0,0,.9),.55,.33,1200)})
shots(b,'06',{'正全':(0,0,(0,0,.96),.80,.68,1000),'侧全':(90,0,(0,0,.96),.80,.68,1000)})
