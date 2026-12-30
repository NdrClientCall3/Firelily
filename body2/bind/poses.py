# 姿势库：和网页 motion.js 同一套角度写法（度，相对静止）。左边写，右边镜像
from core import *
X,Y,Z=np.eye(3); _r=np.load(TP+'/rig.npz'); AX={str(a):v for a,v in zip(_r['axn'],_r['axv'])}; ORG,AL,TH,BK=_r['hand']
un=lambda v:v/np.linalg.norm(v)
UA=un(TL['uarmL']-HD['uarmL']); FA=un(TL['farmL']-HD['farmL']); EL=un(np.cross(UA,-Y)); WF=-un(np.cross(AL,BK)); A0=np.degrees(np.arctan2(UA[0],-UA[2])); S2=1 if np.cross(BK,TH)@AL>0 else -1
eul=lambda p,y,r:rot(Z,y)@rot(X,p)@rot(-Y,r)          # 网页 YXZ 次序：俯仰 p（正=前倾）、转 y、歪 r
MX=np.diag([-1.,1,1]); mir=lambda r:MX@r@MX
HREST=dict(ix=[12,17,9],md=[15,20,11],rg=[18,22,12],lt=[20,22,12])
def hand(f,th=None,sp=(0,0,0,0),delta=False):
    """f: 四指三节的弯曲（从伸直算起；delta=True 是相对静止），th: [绕手长轴, 绕手背轴, 绕拇指向轴, 二节, 三节]"""
    o={}
    for i,k in enumerate(('ix','md','rg','lt')):
        for j in range(3): r=rot(AX[k+'%dL'%(j+1)],f[i][j]-(0 if delta else HREST[k][j])); o[k+'%dL'%(j+1)]=rot(BK,S2*sp[i])@r if j==0 else r
    if th is not None: o['th1L']=rot(AL,th[0])@rot(BK,th[1])@rot(TH,th[2]); o['th2L']=rot(AX['th2L'],th[3]); o['th3L']=rot(AX['th3L'],th[4])
    return o
def arm(a=None,f=0,t=0,e=0,ft=0,wf=0,wd=0,cu=0,cf=0):
    """a 外展（离竖直的角度，静止约 32）f 前抬 t 上臂自转 e 肘 ft 前臂转 wf 腕弯（正=往掌心）wd 腕侧"""
    a=A0 if a is None else a; up=max(0,max(a,f)-60)*.25; c=rot(Z,-cf)@rot(-Y,cu+(up if a>f else up*.5)); Q=rot(X,-f)@rot(-Y,a-A0)@rot(UA,t); h=rot(FA,ft)@rot(WF,wf)@rot(BK,wd)
    q=quat(h); d=q[1:]@FA; tw=np.r_[q[0],FA*d]; tw/=np.linalg.norm(tw); ang=np.degrees(2*np.arctan2(d,q[0]))
    return {'clavL':c,'uarmL':c.T@Q,'farmL':rot(EL,e),'handL':h,'ftwL':rot(FA,ang)}
def leg(h=0,k=0,a=0,toe=0,ab=0,yw=0): return {'thighL':rot(-Y,ab)@rot(Z,yw)@rot(X,-h),'shinL':rot(X,k),'footL':rot(X,a),'toeL':rot(X,-toe)}
def both(p): o=dict(p); o.update({b[:-1]+'R':mir(r) for b,r in p.items() if b[-1]=='L'}); return o
def right(p): return {b[:-1]+'R':mir(r) for b,r in p.items() if b[-1]=='L'}
SOFT=hand([[17,23,12],[21,27,15],[25,30,16],[28,31,16]],[4,0,0,4,4])
FIST=dict(f=[[84,104,68],[86,104,68],[88,104,68],[90,104,68]],sp=(4,0,-4,-9)); PJ=json.load(open(OD+'/poses.json',encoding='utf8')) if os.path.exists(OD+'/poses.json') else {}
def grip(n,**k):
    if n in PJ: p=PJ[n]; return hand([p['f'][q][1:] for q in('ix','md','rg','lt')],p['th'],[p['f'][q][0] for q in('ix','md','rg','lt')])
    return hand(FIST['f'],[25,-18,-15,50,30],FIST['sp'])
HANG=lambda **k:{**arm(**{**dict(a=14,f=1,e=5),**k}),**SOFT}
P={}
P['静止']={}; P['站']=both(HANG())
P['抬臂侧90']=both({**arm(a=90),**SOFT}); P['抬臂前90']=both({**arm(a=8,f=90),**SOFT}); P['抬臂上90']={**both({**arm(a=135),**SOFT})}; P['上举过头']=both({**arm(a=165,t=-30,e=8),**SOFT})
for d in(45,90,130): P['肘%d'%d]=both({**arm(a=20,f=10,e=d),**SOFT})
P['腕下60']=both({**arm(a=40,f=30,e=60,wf=60),**SOFT}); P['腕上60']=both({**arm(a=40,f=30,e=60,wf=-60),**SOFT})
for d in(45,90,120): P['膝%d'%d]={**both(HANG()),**leg(k=d)}
P['坐']=both({**arm(a=16,f=32,e=38,ft=-20),**SOFT,**leg(90,90)}); P['蹲']=both({**arm(a=14,f=62,e=40),**SOFT,**leg(112,132,20)}); P['蹲']['spine']=rot(X,14); P['蹲']['chest']=rot(X,8)
P['单腿抬']={**both(HANG()),**leg(90,80)}; P['踮脚']=both({**HANG(),**leg(a=40,toe=40)})
P['转头60']={**both(HANG()),'neck':rot(Z,20),'head':rot(Z,40)}; P['低头']={**both(HANG()),'neck':rot(X,14),'head':rot(X,26)}
for d in(30,60,90,110): P['抬腿%d'%d]=both({**HANG(),**leg(d,min(d,90))})
