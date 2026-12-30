# 步 8（2190–2400 秒）：鼻子的线已在控制网里，应用一次细分，网格变密一档，眼口按图
from lib import *
import photo
n,P,F,c=densify(*load('steps/step07.npz'))
f=fit.Fit(len(n),F,c,n,solve.land(n,P,.15),1); pat=np.ones(len(f.S.Mx),bool)
for i in range(6):
    if i%3==0: C,r=photo.learn(f.S,P,pat); print('matcap',r)
    P=f.step(P,WVD,wl=.45,wdev=.8,wfair=.4,fair=np.ones(len(n)),maxd=12,photo=dict(w={'q0':1.5,'q1':1.5,'q2':1.5,'q3':1.5,'p1':.8,'p2':.8,'p0':.8},pat=pat,C=C))
print(fit.show(f.residual(P)))
finish('step08','鼻子细分',n,P,F,[2220,2250,2310,2370],['q0','q3','q1','q2'],sub=1)
