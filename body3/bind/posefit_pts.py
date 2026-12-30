# 指腹点：posefit 和出图共用
from core import *; from poses import AX
un=lambda v:v/np.linalg.norm(v)
MX_=np.diag([-1.,1,1])
def pts(p,sd='L'):
    """每根手指：指腹点、近中远节掌侧点、骨点"""
    p={b[:-1]+'L':MX_@p[b]@MX_ for b in p if b[-1]=='R'}|{b:MX_@r@MX_ for b,r in p.items() if b[-1] not in 'LR'} if sd=='R' else p; Rm,tm=fk(p); o={}
    for f in('ix','md','rg','lt','th'):
        for k in(1,2,3):
            b=f+'%dL'%k; j=BI[b]; a=un(TL[b]-HD[b]); n=un(np.cross(a,AX[b])) ; d=cross_back(f,k); r=dict(ix=.0062,md=.0064,rg=.0060,lt=.0053,th=.0078)[f]*(1.1 if k==1 else 1 if k==2 else .84)
            for t,nm in((.55,'m'),(.62 if k==3 else .9,'e')): c=HD[b]*(1-t)+TL[b]*t; o[b[:3]+nm]=Rm[j]@(c-d*r*1.0)+tm[j]; o[b[:3]+nm+'b']=Rm[j]@c+tm[j]
        o[f+'n']=Rm[BI[f+'3L']]@cross_back(f,3)
    return {k:v*[-1,1,1] for k,v in o.items()} if sd=='R' else o
def cross_back(f,k): b=f+'%dL'%k; a=un(TL[b]-HD[b]); return un(np.cross(AX[b],a))      # 指背方向
