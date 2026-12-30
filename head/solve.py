# 控制点反求：面上点 + 各视角轮廓 + 平滑
import numpy as np, sys, os, json
import cc, cams, masks, fit, cage
SK={'e':.55,'d':.6,'l':.7,'m':.7,'j':.35}
def land(names,P0,kf=.35):
    L=[]
    for n in names:
        if n not in cage.T: continue
        x,f,z=cage.T[n]; w=cage.W[n]
        face=n[0] in 'edlm' or n in ('N7','N8','Na','Nb','Nc','O7','O8','O9','T','Q','R7','S','N10')
        L.append((n,(x if x else None,None,z),w)); L.append((n,(None,f,None),w*kf))
    return L
def run(names,P,F,cen,it=12,wv=None,wdev=.6,wfair=.25,wl=.5,camfree=None,levels=2,fairw=None,quiet=False,kf=.35,maxd=25):
    f=fit.Fit(len(names),F,cen,names,land(names,P,kf),levels)
    wv=wv or {k:.35 for k in cams.CAM}
    for i in range(it):
        P=f.step(P,wv,wl=wl,wdev=wdev,wfair=wfair,fair=fairw if fairw is not None else np.ones(len(names)),maxd=maxd)
        if camfree and i in camfree[0]: f.cam_step(P,None,camfree[1])
        if not quiet and (i%3==2 or i==it-1): print(i,fit.show(f.residual(P)),flush=True)
    return P,f
def save(p,names,P,F,sub=2): np.savez(p,P=P,F=np.array([list(f)+[-1]*(4-len(f)) for f in F]),names=np.array(names),sub=sub)
