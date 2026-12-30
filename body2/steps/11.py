# 第 11 步（344–372 秒）：换手的底图；腕口再挤一段当掌，斜着对到底图指根线；分离成单独的物体，和手臂之间留一条缝
import sys; sys.path.insert(0,'G:/Firelily_game/model3d/body2/steps'); from hand import *
b=Body('10'); shotsH('11',[b],{'臂':top(.40,-.03,.80,1000)})
r=b.extrude_ring(A8('Y'),A8('E_'),closed=True)
for i in range(1,9):                                                       # 364 秒：前宽后窄，指根线斜着（食指侧更靠前）
    v=b.v('E_%d'%i); y=v.co.y+.004; v.co.y=-.0035+y*(53/35.); v.co.z=1.1865+(v.co.z-1.183)*(24/29.); v.co.x=.6295-(v.co.y+.0035)*.09
shotsH('11',[b],{'掌':top(.40,-.03,.80,1000)})
h=Hand('+','手')                                                           # 368 秒：P 分离
for n in ('Y','E_'):
    for i in range(1,9): h.add(b.v(n+str(i)).co,('W' if n=='Y' else 'E')+str(i))
for i in range(1,9): j=i%8+1; h.face(['W%d'%i,'W%d'%j,'E%d'%j,'E%d'%i])
bmesh.ops.delete(b.bm,geom=b.vs(A8('E_')),context='VERTS')
for i in range(1,9): h.v('W%d'%i).co.x=.5715
saveall('11',[b,h]); shotsH('11',[b,h],{'分离':top(.40,-.03,.80,1000),'顶近':top(.62,0,.24,3500),'侧近':front(.62,1.18,.24,3500)})
