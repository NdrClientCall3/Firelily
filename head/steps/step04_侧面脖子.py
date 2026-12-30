# 步 4（990–1110 秒）：侧面对红线，理顺下颌，拉出脖子
from lib import *
import importlib; 
n,P,F,c=cage.build([f for f in cage.Fc if not any(v.startswith(('m0','m1','m2')) for v in f)]+cage.CAP)
late=('m','na','nb','nc','ne','N8','N10','Na','Nb','Nc','T','Q','O8','O9','j4')
for k in cage.W:
    if k.startswith(late): cage.W[k]=0.
fw=np.array([4. if x.startswith(late) else 1. for x in n])
import masks; masks.SKIP['q3']=masks.SKIP['q3']+[(1520,1600,440,585)]
P,f=solve.run(n,P,F,c,it=15,wv={'q0':.45,'q3':.45},fairw=fw,maxd=30)
finish('step04','侧面脖子',n,P,F,[990,1050,1110],['q0','q3','q1'])
