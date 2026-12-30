# 步 6（1470–1830 秒）：半侧、俯仰一起核对，后脑、头侧、耳下理顺
from lib import *
n,P,F,c=load('steps/step05.npz')
WV={'q0':.45,'q3':.45,'q1':.4,'q2':.35,'p0':.2,'p1':.2,'p2':.2,'p3':.15}
P,f=solve.run(n,P,F,c,it=15,wv=WV,maxd=18)
finish('step06','整体',n,P,F,[1500,1680,1800],['q0','q3','q1','q2'])
