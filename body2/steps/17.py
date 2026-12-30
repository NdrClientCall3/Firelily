# 第 17 步（596–664 秒）：掌加竖刀让腕口变 16 边；转弯刀把线从腕前引到指根，指根那圈 20 边；掌和手指逐面接上
import sys; sys.path.insert(0,'G:/Firelily_game/model3d/body2/steps'); from hand import *
b=Body('16'); h=Hand('+','手'); C=[(i,i%8+1) for i in range(1,9)]
h.cut([('W%d'%i,'H%d'%i) for i in range(1,9)],A8('V'),.45); h.cut([('U%d'%i,'E%d'%i) for i in range(1,9)],A8('Q'),.45); shotsH('17',[b,h],{'横圈':top(.62,-.004,.24,3500)})      # 600–604 秒
for i,j in((4,5),(5,6),(6,7),(7,8),(8,1),(1,2)): h.knife([('%s%d'%(r,i),'%s%d'%(r,j)) for r in 'WVHGUQE'],' '.join('%s%d%d'%(r,i,j) for r in 'WVHGUQE'))                        # 612 秒：6 刀
h.knife([('W2','W3'),('W3','V3'),('W3','W4')],'W23 z1 W34 z2 z3')                                         # 拇指侧两刀只走在腕前，不进拇指；腕口正好 16 边
wr='W1 W12 W2 W23 W3 W34 W4 W45 W5 W56 W6 W67 W7 W78 W8 W81'.split(); assert all(h.edge(x,y) for x,y in zip(wr,wr[1:]+wr[:1])); print('INFO 腕口边数',len(wr))
c=(-.0035-.0002,1.183)                                                                                    # 腕口 16 点整圆
for k,n in enumerate(wr): a=math.radians(90+22.5*k); v=h.v(n); v.co.y=-.004+.0178*math.cos(a); v.co.z=1.183+.0148*math.sin(a)
V={'顶':top(.62,-.012,.15,5500),'底':(0,-90,(.62,-.012,1.18),.15,.09,5500)}
shotsH('17',[b,h],{'6刀':V['底']})
# 636–652 秒：K 切刀，从指根切进来，拐弯，再切回指根
h.knife([('E2','E12'),('Q2','Q12'),('Q12','U12'),('Q12','Q1'),('E12','E1')],'Ea Qa z4 Qb Eb z5 z6')
h.knife([('E8','E78'),('Q8','Q78'),('Q78','U78'),('Q7','U7'),('Q67','U67'),('Q67','Q6'),('E67','E6')],'Ew Qw z7 z8 z9 Qx Ex y1 y2')
h.knife([('E4','E45'),('Q4','Q45'),('Q45','U45'),('Q45','Q5'),('E45','E5')],'Ec Qc y3 Qd Ed y4 y5'); shotsH('17',[b,h],{'K顶':V['顶'],'K底':V['底']})
ER='E3 E2 Ea E12 Eb E1 E81 E8 Ew E78 E7 E67 Ex E6 E56 E5 Ed E45 Ec E4'.split(); FR='iB3 iB2 iB1 wA1 mB1 wB1 rB1 wC1 pB1 pB8 pB7 pB6 pB5 wC3 rB5 wB3 mB5 wA3 iB5 iB4'.split()
assert all(h.edge(x,y) for x,y in zip(ER,ER[1:]+ER[:1])) and all(h.edge(x,y) for x,y in zip(FR,FR[1:]+FR[:1])); print('INFO 指根圈边数',len(ER))
for e,q in zip(ER,FR): v=h.v(e); w=h.v(q); d=w.co.copy(); d.x-=.0062; v.co=v.co.lerp(d,.75)              # 656 秒：掌口的点对着指根各点挪过去
for i in range(20): j=(i+1)%20; h.face([ER[i],ER[j],FR[j],FR[i]])                                         # 660–664 秒：F 逐面接上
nm=[v[h.L].decode() for v in h.bm.verts]; assert len(nm)==len(set(nm)),[n for n in set(nm) if nm.count(n)>1]
bd=[e for e in h.bm.edges if e.is_boundary]; print('INFO 开口边',len(bd))
saveall('17',[b,h]); shotsH('17',[b,h],{'接顶':V['顶'],'接斜':(110,30,(.650,-.005,1.182),.14,.084,6000),'接底':V['底'],'顶全':top(.62,-.004,.24,3500),'侧全':front(.62,1.18,.24,3500)}); shotsH('17',[b,h],{'细顶':top(.62,-.004,.24,3500),'细底':(0,-90,(.62,-.004,1.18),.24,.144,3500)},sub=2,wire=False)
