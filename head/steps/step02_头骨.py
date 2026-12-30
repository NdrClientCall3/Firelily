# 步 2（270–810 秒）：正面、侧面来回挪点，球变成蛋形头骨；脸只占前下方，太阳穴往下才收
from lib import *
import masks
n,P,F,c=load('steps/step01.npz')
for k in ('q0','q3'): masks.SKIP[k]=masks.SKIP[k]+[(0,1600,585 if k=='q0' else 595,900)]
masks.SKIP['q3']+=[(1180,1420,470,900),(1500,1600,440,560),(1420,1500,560,900)]     # 颈、鼻嘴这一步不管
P,f=solve.run(n,P,F,c,it=25,wv={'q0':.5,'q3':.5},wdev=1.,wfair=.6,maxd=60)
finish('step02','头骨',n,P,F,[330,510,660],['q0','q3','q1'])
