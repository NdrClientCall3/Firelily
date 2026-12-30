# 第 10 步（316–340 秒）：肩口两侧的面往外调出肩宽；肩口挤出手臂到腕；中间切肘圈；正面、侧面、顶面都对底图
import sys; sys.path.insert(0,'G:/Firelily_game/model3d/body2/steps'); from lib import *
b=Body('09'); H='N2o N1o M1o C1o C2o C3o M3o N3o'.split()
b.move('N2o N1o N3o',(.017,0,0)); b.move('M1o M3o',(.012,0,0)); b.move('C1o C3o',(.0075,0,0)); b.move('C2o',(.0070,0,0))       # 320 秒：选中肩口两侧往外拉
b.move('AN SN BN',(.0055,0,.0045)); b.move('AM BM',(.004,0,0)); b.move('X3 X4 X5',(.0015,0,0)); b.move('N2',(.002,0,.001))
shots(b,'10',{'肩宽':(0,0,(0,0,1.10),.60,.36,1100)})
A=lambda p:' '.join(p+str(i) for i in range(1,9))
b.extrude_ring(' '.join(H),A('Y'),closed=True)                                                        # 324–328 秒：挤到腕，沿 X 压平
b.flat(A('Y'),0,.568); b.ellipse(A('Y'),(-.004,1.183),.0175,.0145,90,axes=(1,2)); shots(b,'10',{'挤臂':(0,0,(.20,0,1.10),.95,.57,900)})
b.cut([(h,'Y%d'%(i+1)) for i,h in enumerate(H)],A('E'),.53); b.flat(A('E'),0,.353); b.ellipse(A('E'),(-.004,1.183),.0252,.0262,90,axes=(1,2))    # 332 秒：肘圈
b.smooth((.09,0,1.21),.06,.15,1,A('E'))                                                               # 336 秒：侧面看肩口，理顺
b.save('10')
for r,c in(('E',(.353)),('Y',(.568))): V=[b.v(r+str(i)).co for i in range(1,9)]; print('INFO 臂 x%.3f 上下厚 %.1f 前后宽 %.1f'%(c,(max(v.z for v in V)-min(v.z for v in V))*1e3,(max(v.y for v in V)-min(v.y for v in V))*1e3))
shots(b,'10',{'正臂':(0,0,(.26,0,1.17),.80,.48,1100),'侧肩':(90,0,(0,0,1.20),.40,.24,1500),'腕':(0,0,(.50,0,1.18),.25,.15,2400),'正全':(0,0,(.10,0,1.03),1.0,.60,1100),'侧全':(90,0,(0,0,1.03),1.0,.60,1100)})
shots(b,'10',{'顶':(0,90,(.30,0,1.2),.80,.40,1100)})
