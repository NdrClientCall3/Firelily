# 步 7（1830–2190 秒）：正面嘴角脸颊微微鼓起、侧面对线、斜看检查；加入明暗差修起伏
from lib import *
import photo
n,P,F,c=load('steps/step06.npz')
WV={'q0':.45,'q3':.45,'q1':.4,'q2':.35,'p0':.2,'p1':.2,'p2':.2,'p3':.15}
f=fit.Fit(len(n),F,c,n,solve.land(n,P,.15)); pat=np.ones(len(f.S.Mx),bool)
for i in range(12):
    if i%4==0: C,r=photo.learn(f.S,P,pat); print('matcap',r)
    P=f.step(P,WV,wl=.45,wdev=.6,wfair=.2,fair=np.ones(len(n)),maxd=15,photo=dict(w={'q0':1.5,'q1':1.5,'q2':1.5,'q3':1.5,'p1':.8,'p2':.8,'p0':.8},pat=pat,C=C))
    if i%4==3: print(i,fit.show(f.residual(P)),flush=True)
finish('step07','脸部调形',n,P,F,[1920,2100,2130,2160],['q0','q3','q1','p2'])
