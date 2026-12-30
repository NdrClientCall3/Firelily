# 步 9（2400–3270 秒）：密网格逐处对图；颅骨和耳周加重平滑，明暗只管脸
from lib import *
import photo
n,P,F,c=load('steps/step08.npz')
for k in cage.W:
    if k.startswith('n3'): cage.W[k]=4.
    if k.startswith('n2'): cage.W[k]=1.5
for v in ('q0','q1','q2','q3'): 
    b=cams.CAM[v]['box'][0]; photo.BAD[v].append((b,b+400,628,900)); fit.masks.SKIP[v].append((0,1600,630,900))
f=fit.Fit(len(n),F,c,n,solve.land(n,P,.12),1); pat=np.ones(len(f.S.Mx),bool)
def region(X):
    """X 半边坐标 -> 平滑权重、明暗权重"""
    x,y,z=np.abs(X[:,0]),X[:,1],X[:,2]; s=lambda t,a,b:np.clip((t-a)/(b-a),0,1)
    skull=np.maximum(s(z,235,275),s(-y,-120,-80)); ear=np.exp(-(((y-25)/62)**2+((z-135)/75)**2)**2)*(x>70)
    neck=s(-z,-5,25)
    return 1+2.2*skull+4*ear+3*neck, np.clip(1-.8*skull-.95*ear-.7*neck,.03,1)
W={'q0':2.5,'q1':2.5,'q2':2.5,'q3':2.5,'p1':1.2,'p2':1.2,'p0':1.2}
for i in range(15):
    V=f.S.pos(P); fw,_=region(P); _,vw=region(V)
    if i%3==0: C,r=photo.learn(f.S,P,pat); print('matcap',r,flush=True)
    P=f.step(P,WVD,wl=.4,wdev=.5,wfair=.45,fair=fw,maxd=10,photo=dict(w=W,pat=pat,C=C,vw=vw))
print(fit.show(f.residual(P)))
finish('step09','精调',n,P,F,[2430,2460,2490,2520],['q0','q3','q1','q2'],sub=1)
