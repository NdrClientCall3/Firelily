# 第 22 步（884–904 秒）：踝口往下挤到底；前面两个面往前挤成斜脚背；后面补跟、补底
import sys; sys.path.insert(0,'G:/Firelily_game/model3d/body2/steps'); from foot import *
b=Body('21'); h=Hand('+','手'); o=Foot('+','脚'); SV=(90,0,(.065,-.02,.085),.32,.192,2800)
for i in range(1,9): o.add(b.v('Z%d'%i).co,'A%d'%i)
for i in range(1,9): o.add(b.v('Z%d'%i).co*1.,'O%d'%i); o.v('O%d'%i).co.z=0
for i in range(1,9): j=i%8+1; o.face(['A%d'%i,'A%d'%j,'O%d'%j,'O%d'%i])
shotsH('22',[b,o],{'直下':SV,'剪影':(90,0,(.065,-.02,.20),.70,.42,1300)})                                                    # 888 秒
fs=[o.fc('A2 A3 O3 O2'),o.fc('A3 A4 O4 O3')]; pos={n:o.v(n).co.copy() for n in 'A2 A3 A4 O2 O3 O4'.split()}             # 892 秒：前面往前挤
r=bmesh.ops.extrude_face_region(o.bm,geom=fs); nv=[g for g in r['geom'] if isinstance(g,bmesh.types.BMVert)]
bmesh.ops.delete(o.bm,geom=[f for f in fs if f.is_valid],context='FACES_ONLY')
for n,p in pos.items(): o.name(min(nv,key=lambda q:(q.co-p).length),{'A':'T','O':'B'}[n[0]]+n[1])
bmesh.ops.delete(o.bm,geom=[o.fc('T2 T3 B3 B2'),o.fc('T3 T4 B4 B3')],context='FACES_ONLY')                                 # 前口留给脚趾
for n,u,f,z in(('T2',-35,150,28),('T3',0,156,28),('T4',38,134,21),('B2',-35,150,0),('B3',0,156,0),('B4',38,134,0)): o.put(n,u,f,z)
shotsH('22',[b,o],{'前挤':SV})
o.add(pw(2,45,0),'C')                                                                                                     # 896 秒：F 补底
for q in('O2 O3 C O1','O3 O4 O5 C','O1 C O7 O8','C O5 O6 O7'): o.face(q)
for n,u,f in(('O1',-26,52),('O2',-27,80),('O3',1,84),('O4',31,80),('O5',29,50),('O6',19,10),('O7',0,-3),('O8',-19,10)): o.put(n,u,f,0)       # 跟往后补到底图
o.cut([('A2','T2'),('A3','T3'),('A4','T4'),('O4','B4'),('O3','B3'),('O2','B2')],'M2 M3 M4 N4 N3 N2',.52)
o.nudge('M2 M3 M4',0,0,2)
saveall('22',[b,h,o]); shotsH('22',[b,o],{'侧':SV,'正':(0,0,(.0,-.03,.085),.32,.192,2800),'底':(20,-50,(.065,-.02,.05),.32,.192,2800)}); shotsH('22',[b,o],FV())
