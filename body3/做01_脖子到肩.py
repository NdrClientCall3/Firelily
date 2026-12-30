import sys; sys.path.insert(0,'G:/Firelily_game/model3d/body3/tools')
from ops import *
m=M(); S={}
def snap(k): import copy; S[k]=m.data()
# 133-146 秒：头的脖口整圈，隔一个溶解掉，剩 8 边
for k,p in enumerate([(0,-49.7,1265.9),(27.8,-36.4,1265.9),(37.2,-1.9,1265.9),(25.4,24.5,1265.9),(0,27.9,1265.9)]): m.add(f'a{k}',p)
A=[f'a{k}' for k in range(5)]; B=[f'b{k}' for k in range(5)]; C=[f'c{k}' for k in range(5)]
# 146-148 秒：往下挤到脖根
m.extrude(A,B,(0,1,-20))
# 149 秒：再往下挤到腋窝高度，略放大
m.extrude(B,C,(0,2,-108))
for k in C: v=m.n[k]; v.co.x*=1.15; v.co.y=(v.co.y+10)*1.15-10
snap('149')
# 150-152 秒：选侧面两片，沿 X 往外挤到肩宽（区域挤出：老侧面去掉，长出上、下、前、后四条墙）
for f in [f for f in m.bm.faces if {m.n['b2'],m.n['c2']}<=set(f.verts)]: m.bm.faces.remove(f)
for k in '123':
    for r in 'bc': m.add(r+k+'h',m.n[r+k].co+Vector((72,0,0)))
for r in 'bc':
    for i,j in (('1','2'),('2','3')):
        q=[r+i,r+j,r+j+'h',r+i+'h']; m.face(*(q if r=='b' else q[::-1]))
m.face('b1','b1h','c1h','c1'); m.face('b3','c3','c3h','b3h')
E=[e for e in m.bm.edges if set(e.verts)=={m.n['b2'],m.n['c2']}]; bmesh.ops.delete(m.bm,geom=E,context='EDGES') if E else None
snap('152')
# 153-156 秒：底圈沿 Y 放大到胸的厚度
for k in list(m.n):
    if k[0]=='c': v=m.n[k]; v.co.y=(v.co.y-2)*2.0-2
snap('155')
# 157 秒：中间横切一圈（前墙、后墙）
m.cut('b0','c0',lambda a,b:'m'+a[1:],.5); m.cut('b4','c4',lambda a,b:'m'+a[1:],.5); snap('157')
# 159-167 秒：侧面是洞；洞边 8 点整圆、缩小、挪到胳膊根
H=['b2h','b3h','m3h','c3h','c2h','c1h','m1h','b1h']
for i,k in enumerate(H):
    t=math.radians(90-45*i); m.n[k].co=Vector((104+3*math.sin(t),10+36*math.cos(t),1194+36*math.sin(t)))
snap('167')
# 180-182 秒：几个点挪正；绕袖口再切一圈
m.g(b0=(0,-47,1240),b1=(29,-41,1244),b2=(43,-3,1251),b3=(31,29,1255),b4=(0,35,1256),
    m0=(0,-65,1184),m1=(36,-65,1186),m3=(36,69,1192),m4=(0,65,1194))
L=m.cut('c1','c1h',lambda a,b:a+'l',.72); snap('182')
# 184-185 秒：删掉洞下方内侧那两片底面，躯干底口打开
bmesh.ops.delete(m.bm,geom=[f for f in m.bm.faces if m.n['c2'] in f.verts],context='FACES'); m.n.pop('c2'); snap('185')
# 186-191 秒：仰视，把底口一圈挪圆
m.g(c0=(0,-75,1120),c1=(36,-73,1122),c1l=(88,-46,1130),c2l=(104,4,1128),c3l=(92,50,1138),c3=(38,73,1138),c4=(0,71,1138),
    m1l=(80,-46,1190),b1l=(72,-24,1238),b2l=(72,6,1245),b3l=(74,34,1240),m3l=(82,56,1194))
snap('191')
print(m.check()); m.save('steps/01.json')
import pickle; pickle.dump(S,open('tmp/S01.pkl','wb'))
for k,sh in {'149':[('正',(0,0,1200),420)],'152':[('正',(0,0,1200),420)],'155':[('侧',(0,0,1200),420)],'157':[('侧',(0,0,1200),420)],'167':[('侧',(0,0,1200),420)],'182':[('侧',(0,0,1200),420)],'185':[((60,15),(0,0,1200),420)],'191':[('仰',(0,0,1200),420),('正',(0,0,1200),420),((35,30),(0,0,1200),420)]}.items(): show(S[k],sh,f'tmp/s01_{k}',W=560,H=400)
