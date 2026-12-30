# 步 3（810–990 秒）：换成照 A_布线 走线的控制网；眼窝压进去并开口，脸前部鼓出来。鼻、嘴、颈先是平的占位
from lib import *
MC=[['m1u','m10','m16','m1w'],['m10','m11','m15','m16'],['m11','m12','m14','m15']]
def part(skip,extra=[]):
    return cage.build([f for f in cage.Fc if not any(v.startswith(skip) for v in f)]+cage.CAP+extra)
n,P,F,c=part(('m0','m1','m2','n'))
late=('m','na','nb','nc','ne','N8','N10','Na','Nb','Nc','T','Q','O8','O9','j4')
W0=dict(cage.W)
for k in cage.W:
    if k.startswith(late): cage.W[k]=.0
fw=np.array([4. if x.startswith(late) else 1. for x in n])
import masks; masks.SKIP['q3']=masks.SKIP['q3']+[(1520,1600,440,585),(1180,1450,560,900)]; masks.SKIP['q0']=masks.SKIP['q0']+[(0,1600,590,900)]
P,f=solve.run(n,P,F,c,it=15,wv={'q0':.45,'q3':.45},fairw=fw,maxd=30)
finish('step03','眼窝',n,P,F,[840,870,930],['q0','q3','q1'])
