# 从参考图抽出每个头的剪影 -> tmp/sil.npz
import numpy as np, sys
sys.path.insert(0,'.')
from img import *
import os as _o
R=_o.path.join(_o.path.dirname(_o.path.abspath(__file__)),'..','..','refs','泥塑','')
def mask(p,tol):
    a=load(R+p); 
    out=np.zeros(a.shape[:2],bool)
    # 背景：每行两侧边缘的颜色做平滑估计
    bg=np.median(a[:, list(range(0,18))+list(range(1585,1600))],axis=1)
    k=np.ones(41)/41
    bg=np.stack([np.convolve(np.pad(bg[:,c],20,'edge'),k,'valid') for c in range(3)],1)
    d=np.abs(a-bg[:,None]).max(2)
    free=d<tol
    m=flood(free,[(0,x) for x in range(1600)]+[(899,x) for x in range(1600)])
    return ~m,d
xs=[(0,407),(407,790),(790,1184),(1184,1600)]
res={}
c,_=mask('A_上色.jpg',.10); g,dg=mask('A_四视图.jpg',float(sys.argv[1]) if len(sys.argv)>1 else .035)
p,dp=mask('A_俯仰.jpg',float(sys.argv[1]) if len(sys.argv)>1 else .035)
save('tmp/m_c.png',c.astype(float)); save('tmp/m_g.png',np.abs(g*1.-c*1.)); save('tmp/m_p.png',p.astype(float))
np.savez_compressed('tmp/sil.npz',c=c,g=g,p=p)
