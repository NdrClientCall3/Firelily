# 第 26 步（1028–1108 秒）：脚和腿分开，断口留一小段；细分一档；脚趾内侧的点两两并成趾缝；脚趾和脚掌逐面接上；脚背加两圈
import sys; sys.path.insert(0,'G:/Firelily_game/model3d/body2/steps'); from foot import *
b=Body('25'); h=Hand('+','手'); o=Foot('+','脚'); t=Foot('+','趾')
o.extrude_ring(A8('A'),A8('R'),closed=True); o.flat(A8('R'),2,.0985)                                    # 1036 秒：分离，断口留一段，和腿留缝
for i,(u,f) in {1:(-24.5,45),2:(-17.5,68),3:(0,80),4:(17.5,67),5:(24.5,43),6:(17,20),7:(0,9.5),8:(-17,21)}.items(): o.put('A%d'%i,u,f,86-(4 if i==3 else 1.5 if i in(2,4) else 0))
SV=(90,0,(.065,-.035,.065),.30,.18,3000); shotsH('26',[b,o,t],{'分离':(30,16,(.055,-.04,.09),.36,.216,2500)})
o.subname(); shotsH('26',[b,o,t],{'细分':SV})                                                            # 1044 秒：细分一档，应用
o.knife([('T3+T4','T4'),('T4','M4+T4'),('B4+T4','#B4+M4+N4+T4'),('B4','B4+N4'),('B3+B4','B4')],'Tn w1 w2 w3 Bn y1 y2')      # 前口外侧绕一刀：上下各多一点，正好 14 点
E1=lambda x,y:'+'.join(sorted((x,y)))
for k in range(1,5):                                                                                    # 1068–1076 秒：趾缝并点；中间那点往前送，缝是斜面
    for x,y,z,f,dz in(('b','a','1',-1.0,-1.5),('c','g','2',4.0,-1.0),('d','e','3',2.5,1.2)): n='q%d%s'%(k,z); t.merge('%d0%s'%(k,x),'%d0%s'%(k+1,y),n); t.nudge(n,0,f,dz)
shotsH('26',[b,o,t],{'并缝':(150,32,tuple(pw(4,165,12)),.12,.072,7500)},arm=False)
o.joinfrom(t); bmesh.ops.delete(t.bm,geom=t.bm.verts[:],context='VERTS'); t.L=t.bm.verts.layers.string.get('n')
FR=['B2+T2','T2','T2+T3','T3','T3+T4','Tn','T4','B4+T4','B4','Bn','B3+B4','B3','B2+B3','B2']; TR=['10g','10a','q11','q21','q31','q41','50b','50c','50d','q43','q33','q23','q13','10e']
assert all(o.edge(x,y) for x,y in zip(FR,FR[1:]+FR[:1])) and all(o.edge(x,y) for x,y in zip(TR,TR[1:]+TR[:1]))
for a,c in zip(FR,TR): v=o.v(a); d=loc(o.v(c).co); d[1]-=9; v.co=v.co.lerp(Vector(pw(*d)),.8)             # 1092 秒：脚掌前口的点对着趾根挪
for i in range(14): j=(i+1)%14; o.face([FR[i],FR[j],TR[j],TR[i]])                                         # 1100 秒：F 逐面接上
f4=lambda *q:'#'+'+'.join(sorted(q))
Mr=['M2','M2+M3','M3','M3+M4','M4','M4+N4','N4','N3+N4','N3','N2+N3','N2','M2+N2']
MT=['M2+T2',f4('M2','M3','T2','T3'),'M3+T3',f4('M3','M4','T3','T4'),'M4+T4',f4('B4','M4','N4','T4'),'B4+N4',f4('B3','B4','N3','N4'),'B3+N3',f4('B2','B3','N2','N3'),'B2+N2',f4('B2','M2','N2','T2')]
MA=['A2+M2',f4('A2','A3','M2','M3'),'A3+M3',f4('A3','A4','M3','M4'),'A4+M4',f4('A4','M4','N4','O4'),'N4+O4',f4('N3','N4','O3','O4'),'N3+O3',f4('N2','N3','O2','O3'),'N2+O2',f4('A2','M2','N2','O2')]
o.cut(list(zip(Mr,MT)),' '.join('d%d'%i for i in range(12)),.5); o.cut(list(zip(MA,Mr)),' '.join('c%d'%i for i in range(12)),.5)           # 1108 秒：脚背两圈
print('INFO 开口边',sum(e.is_boundary for e in o.bm.edges))
bpy.data.objects.remove(t.ob); saveall('26',[b,h,o]); shotsH('26',[b,o],{'接上':(-28,42,tuple(pw(-6,160,12)),.13,.078,7000),'加圈':(-90,0,(.065,-.035,.065),.30,.18,3000)}); shotsH('26',[b,o],FV()); shotsH('26',[b,o],{'细侧':(-90,0,(.065,-.035,.065),.24,.150,5000),'细半':(-35,22,(.065,-.045,.045),.26,.156,4600)},sub=2,wire=False)
