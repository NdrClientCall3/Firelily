# 第 33 步（1472–1500 秒）：接手：腕处桥接，平滑；肘、上臂过渡
import sys; sys.path.insert(0,'G:/Firelily_game/model3d/body2/steps'); from body import *
b=Whole('32'); y16=ring16(G8('Y')); w16=['h:'+n for n in 'W1 W12 W2 W23 W3 W34 W4 W45 W5 W56 W6 W67 W7 W78 W8 W81'.split()]
for n in y16: b.v(n).co.x=.5505                                                                                                     # 1472 秒：留出一段
b.afit(y16,1.018); shotsH('33',[b],{'断口':(20,14,(.57,0,1.183),.14,.084,6500)})
b.bridge(y16,w16); b.cut(list(zip(y16,w16)),' '.join('p%d'%i for i in range(16)),.5)
nail=[v[b.L].decode() for f in b.bm.faces if f.material_index==2 for v in f.verts]; fing=[v[b.L].decode() for v in b.bm.verts if v[b.L].decode()[:2]=='h:' and v[b.L].decode()[2] in 'imrpt']
for _ in range(3): b.smooth((.572,-.004,1.183),.030,.35,1,fing)                                                                        # 1476–1484 秒：Shift 平滑
b.grab((.578,-.004,1.198),(0,0,-.0010),.020); b.grab((.552,-.004,1.196),(0,0,.0008),.022); b.smooth((.575,-.004,1.195),.030,.25,2,fing)      # 手背到前臂一条顺线
for r in(y16,['p%d'%i for i in range(16)]): b.afit(r,1.03)
b.grab((.400,-.004,1.158),(0,0,-.0012),.050); b.grab((.353,.022,1.180),(0,.0016,0),.016); b.grab((.353,-.030,1.183),(0,.0008,0),.018)      # 1488–1496 秒：前臂肉、肘骨点、肘窝
HL='N2o N1o M1o C1o C2o C3o M3o N3o'.split(); r0,r1,r2,r3,r4=ring16(HL),midrow(HL,G8('Fa')),ring16(G8('Fa')),midrow(G8('Fa'),G8('Ea')),ring16(G8('Ea')); S16=lambda p:['%s%d'%(p,i) for i in range(16)]
b.cut(list(zip(r0,r1)),' '.join(S16('Aa')),.36); b.cut(list(zip(S16('Aa'),r1)),' '.join(S16('Ab')),.5)      # 1492–1500 秒：肩到上臂加密，圈距和前臂一致
b.cut(list(zip(r1,r2)),' '.join(S16('Ac')),.5); b.cut(list(zip(r2,r3)),' '.join(S16('Ad')),.5); b.cut(list(zip(r3,r4)),' '.join(S16('Ae')),.5)
for r in(S16('Ab'),r1,S16('Ac'),S16('Ad'),S16('Ae')): b.afit(r,1.018)
if __name__=='__main__':
    b.save('33'); shotsH('33',[b],{'接手':(20,14,(.57,0,1.183),.14,.084,6500),'侧':(0,0,(.56,0,1.178),.24,.144,3800),'顶':(0,90,(.56,0,1.2),.24,.144,3800),'前臂':(0,0,(.38,0,1.17),.50,.30,2000),'顶臂':(0,90,(.33,0,1.2),.72,.432,1500),'正全':FULL['正全']}); shotsH('33',[b],{'细正臂':(0,0,(.38,0,1.17),.66,.24,2000),'细顶臂':(0,90,(.38,0,1.2),.66,.24,2000),'细腕':(25,28,(.57,0,1.18),.24,.16,4500)},sub=1,wire=False)
