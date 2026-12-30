# 弯曲测试：生成姿势和视角
import sys,json,numpy as np; sys.path.insert(0,'tools'); from pose import *
X,Y,Z=np.eye(3); t=np.array([.46,0,-.888]); efl=np.cross(t,-Y); wfl=-np.cross(D,Nn)
el=lambda a:{'farmL':(efl,a)}
def raise_(a): r=a-27; return {'clavL':(-Y,max(0,(a-60))*.25),'uarmL':(-Y,r-max(0,(a-60))*.25)}
P={'肘30':el(30),'肘90':el(90),'肘130':el(130),'膝30':{'shinL':(X,30)},'膝90':{'shinL':(X,90)},'膝120':{'shinL':(X,120)},
 '抬臂45':raise_(45),'抬臂90':raise_(90),'抬臂150':raise_(150),'前伸90':{'clavL':(-Z,12),'uarmL':(np.cross(t,-Y),85)},
 '腕下50':{'handL':(wfl,50)},'腕上50':{'handL':(wfl,-50)},'抬腿60':{'thighL':(-X,60),'shinL':(X,50)},'抬腿90':{'thighL':(-X,90),'shinL':(X,90)},'坐下':mirror({'thighL':(-X,90),'shinL':(X,90)}),'踮脚':mirror({'footL':(X,38),'toeL':(-X,38)}),'转头40':{'neck':(Z,13),'head':(Z,27)}}
def corr(n,p,Q): return Q
try: from corrective import corr
except ImportError: pass
o=dict(F=R['F'],part=R['part'],mat=R['mat']); V=[]; h=np.load(H+'tmp/head.npz'); hp=h['P']; o['HF']=h['F']
S=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); rr=np.hypot(hp[:,0],hp[:,1]+.01); wh=np.where((rr<.060)&(hp[:,2]<1.325),.18+.82*S(hp[:,2],1.2662,1.318),1.); HW=np.zeros((len(hp),len(BN))); HW[:,BN.index('head')]=wh; HW[:,BN.index('neck')]=1-wh
for n,p in P.items():
    o['P_'+n]=(lbs(p) if '--无修正' in sys.argv else corr(n,p,lbs(p))); o['H_'+n]=lbs(p,hp,HW)
    M=mats(p); at=lambda b,e=0: (M[BN.index(b)]@np.r_[R['head'][BN.index(b)]*(1-e)+R['tail'][BN.index(b)]*e,1])[:3]
    if '肘' in n: c=at('farmL',.25); vs=[(0,0),(90,0),(180,0)]; w=.42
    elif '膝' in n: c=at('shinL',.1); vs=[(90,0),(20,0),(160,0)]; w=.52
    elif '臂' in n or '前伸' in n: c=np.array([.10,-.05,1.15]); vs=[(0,0),(60,10),(180,0)]; w=.72
    elif '腕' in n: c=at('handL',.2); vs=[(0,0),(90,0),(180,0)]; w=.26
    elif '腿' in n or n=='坐下': c=np.array([.06,-.12,.70]); vs=[(90,0),(0,0),(200,0)]; w=.80
    elif n=='踮脚': c=np.array([.07,-.04,.06]); vs=[(90,0),(30,10),(160,0)]; w=.34
    else: c=np.array([0,-.02,1.25]); vs=[(0,0),(60,0),(180,0)]; w=.42
    for k,(y,pt) in enumerate(vs): V.append(dict(pose=n,yaw=y,pit=pt,c=list(map(float,c)),wh=[w,w],pp=420/w,out=f'tmp/b_{n}_{k}.png'))
np.savez('tmp/bend.npz',**o); json.dump(V,open('tmp/bend.json','w',encoding='utf8'))
half=len(V)//2//3*3; json.dump(V[:half],open('tmp/bend0.json','w',encoding='utf8')); json.dump(V[half:],open('tmp/bend1.json','w',encoding='utf8'))
json.dump(list(P),open('tmp/bend_names.json','w',encoding='utf8'))
