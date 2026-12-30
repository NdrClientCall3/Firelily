# 坐和抬腿时臀、大腿根的目标形状：直接用 形体4/工具/坐姿规则.py 的公式（髋补、压凳），这里只负责接上我们的权重和骨架
import os,importlib.util; from core import *; from poses import both,leg,X
_s=importlib.util.spec_from_file_location('坐姿规则',B2+'/形体4/工具/坐姿规则.py'); G=importlib.util.module_from_spec(_s); _s.loader.exec_module(G)
SIT=94; TILT=4.                                    # 坐：大腿水平、骨盆前倾 4 度，所以相对骨盆弯 94 度
def full_target(a,W):
    G.胀=.14 if a<=SIT else .05                    # 再往上折就不多鼓了
    tilt=TILT+SIT-a if a>=90 else 0.; p=both(leg(a)); p['hips']=rot(X,tilt); Rm,tm=fk(p); Q=lbs(HI0,W,p); wp=W[:,BI['hips']]; near=(HI0[:,2]>.55)&(HI0[:,2]<1.0)
    for s,m in(('L',HI0[:,0]>=-1e-9),('R',HI0[:,0]<-1e-9)):
        i=np.nonzero(m&near&(wp+W[:,BI['thigh'+s]]>1e-4))[0]; j=BI['thigh'+s]; h=Rm[j]@HD['thigh'+s]+tm[j]; Q[i]=G.髋补(Q[i],HI0[i],W[i,j],wp[i],h,Rm[BI['hips']],Rm[j])
    if a>=90:                                      # 坐是真凳子；抬腿 115 底下没有凳子，用同一套只把往下坠的托住，托面低一些
        leg_=W[:,[BI[b] for b in('hips','thighL','thighR','shinL','shinR')]].sum(1); 区=G._s((HI0[:,2]-.47)/.06)*G._s((.93-HI0[:,2])/.06)*leg_; h=Rm[BI['thighL']]@HD['thighL']+tm[BI['thighL']]; Q,q=G.压凳(Q,FQ,区,h[2]-G.坐高-(0 if a==SIT else .015)); print('压凳挤出 mm %.1f'%(q*1e3))
    b=BI['hips']; return (Q-tm[b])@Rm[b]            # 退回骨盆坐标
def target(a,vi):
    """返回 (目标点, 每点跟多紧)。只管骨盆和大腿的后面、底下、侧面；前面让软体去折"""
    W=np.load(TP+'/w.npz')['WH']; T=full_target(a,W)[vi]; P=HI0[vi]; c=HD['thighL']; front=SM(c[1]+.004-P[:,1],0,.035); w=(1-front)*(1-SM(P[:,2],c[2]+.09,c[2]+.13))
    return T,w*(1.6 if a==SIT else 1.0 if a>=90 else .8*float(SM(a,10,60)))
