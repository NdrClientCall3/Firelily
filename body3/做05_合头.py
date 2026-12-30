# 视频 1:55 的讲解和 1503/1527 秒：身体脖口对到头的脖口（头 32 边，身体 16 边），4 边收 2 边，全四边
import sys; sys.path.insert(0,'G:/Firelily_game/model3d/body3/tools')
from ops import *
m=M.load(sys.argv[-1] if sys.argv[-1].endswith('.json') else 'steps/04.json'); bm=m.bm
hd=json.load(open('底图/头_低面.json')); HP=[Vector(p)*1000 for p in hd['P']]
ids=[226,775,225,778,227,780,228,782,229,784,230,786,231,788,232,790,233]; top=[HP[i] for i in ids]
bv=sorted([v for v in bm.verts if v.is_boundary and v.co.z>1250 and any(e.is_boundary and e.other_vert(v).co.z>1250 for e in v.link_edges)],key=lambda v:v.co.y)
bv=[v for v in bv if abs(v.co.z-1266)<4]; print('脖口点',len(bv)); assert len(bv)==9
ang=lambda p:math.atan2(p.x,-(p.y+11)); bv.sort(key=lambda v:ang(v.co))
low=[]                                                                     # 下一圈
for v in bv: low.append([e.other_vert(v) for e in v.link_edges if e.other_vert(v) not in bv][0])
bmesh.ops.delete(bm,geom=bv,context='VERTS')
T=[bm.verts.new(p) for p in top]
low2=[Vector(v.co) for v in low]
for i,v in enumerate(low):                                                    # 紧挨脖口的一圈跟上头的粗细
    t=top[2*i]; v.co=Vector((t.x*1.03,(t.y+11)*1.04-11,v.co.z-3)) if 0<i<8 else Vector((0,(t.y+11)*1.04-11,v.co.z-3))
for q in range(4):
    t=T[4*q:4*q+5]; b=low[2*q:2*q+3]; I=[]
    for j in (1,2,3):
        c=t[j].co.lerp(b[0].co.lerp(b[2].co,j/4) if j!=2 else b[1].co,.5); I.append(bm.verts.new(c))
    for f in ((t[0],t[1],I[0],b[0]),(t[1],t[2],I[1],I[0]),(t[2],t[3],I[2],I[1]),(t[3],t[4],b[2],I[2]),(b[0],I[0],I[1],b[1]),(b[1],I[1],I[2],b[2])): bm.faces.new(f).material_index=0
m.fix()
keep=set(T)
for _ in range(4):                                                            # 揉顺，脖口不动
    N={v:sum((e.other_vert(v).co for e in v.link_edges),Vector())/len(v.link_edges) for v in bm.verts if v not in keep and v.co.z>1222 and abs(v.co.x)<62 and abs(v.co.x)>1e-4}
    N.update({v:Vector((0,*(sum((Vector((0,e.other_vert(v).co.y,e.other_vert(v).co.z)) for e in v.link_edges),Vector())/len(v.link_edges))[1:])) for v in bm.verts if v not in keep and v.co.z>1222 and abs(v.co.x)<1e-4})
    for v,c in N.items(): v.co=v.co.lerp(c,.45*min(1,(v.co.z-1222)/14))
print(m.check()); m.save('steps/05.json')
