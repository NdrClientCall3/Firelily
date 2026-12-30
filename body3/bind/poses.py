# 姿势库：和网页 motion.js 同一套角度写法（度，相对静止）。左边写，右边镜像
from core import *
X,Y,Z=np.eye(3); _r=np.load(TP+'/rig.npz'); AX={str(a):v for a,v in zip(_r['axn'],_r['axv'])}; ORG,AL,TH,BK=_r['hand']
un=lambda v:v/np.linalg.norm(v)
UA=un(TL['uarmL']-HD['uarmL']); FA=un(TL['farmL']-HD['farmL']); EL=un(np.cross(UA,-Y)); WF=-un(np.cross(AL,BK)); A0=np.degrees(np.arctan2(UA[0],-UA[2])); S2=1 if np.cross(BK,TH)@AL>0 else -1
eul=lambda p,y,r:rot(Z,y)@rot(X,p)@rot(-Y,r)          # 网页 YXZ 次序：俯仰 p（正=前倾）、转 y、歪 r
MX=np.diag([-1.,1,1]); mir=lambda r:MX@r@MX
HREST=dict(ix=[9,13,6],md=[12,17,8],rg=[14,21,9],lt=[15,24,11])      # 手2/解剖.py 的静止弯曲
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
def _fr(a,b): x=un(a); y=un(b-x*(b@x)); return np.stack([x,y,np.cross(x,y)],1)
def reach(w,pole,al,bk,torso={},cu=0,cf=0):
    """左手腕放到 w（世界坐标，米），肘朝 pole，手指朝 al，手背朝 bk；torso 是躯干已经摆好的旋转。右手先按镜像写再用 right()"""
    Rm,tm=fk(torso); j=BI['chest']; inv=lambda v:Rm[j].T@np.asarray(v,float); c=rot(Z,-cf)@rot(-Y,cu); w=c.T@(Rm[j].T@(np.asarray(w,float)-tm[j])-HD['clavL'])+HD['clavL']-HD['uarmL']; dr=lambda v:c.T@inv(v)
    v1,v2=HD['farmL']-HD['uarmL'],HD['handL']-HD['farmL']; ks=np.linspace(0,150,3001); L=np.array([np.linalg.norm(v1+rot(EL,k)@v2) for k in ks[::20]]); k=float(np.interp(-min(np.linalg.norm(w),L.max()),-L,ks[::20])); q2=rot(EL,k); u=v1+q2@v2
    q1=_fr(w,np.cross(dr(pole),w))@_fr(u,EL).T; want=_fr(inv(al),inv(bk))@_fr(AL,BK).T; h=(c@q1@q2).T@want; q=quat(h); d=q[1:]@FA; tw=np.r_[q[0],FA*d]; tw/=np.linalg.norm(tw)+1e-12
    return {'clavL':c,'uarmL':q1,'farmL':q2,'handL':h,'ftwL':rot(FA,np.degrees(2*np.arctan2(d*np.sign(q[0]+1e-12),abs(q[0]))))}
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

# ---------------- 整身姿势：骨盆、躯干给角度，腿按脚的位置自动够，胳膊给上臂和前臂的朝向（世界轴；右边按镜像写） ----------------
def _al(a,b): a,b=un(np.asarray(a,float)),un(np.asarray(b,float)); v=np.cross(a,b); c=a@b; K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K/(1+c)
I3=np.eye(3)
def body(move=(0,0,0),hips=I3,spine=I3,chest=I3,neck=I3,head=I3,feet=None,arms=None,clav=(0,0),fingers=None):
    """feet: {'L':dict(d=脚掌平移, yaw=外撇, hl=抬跟度数（负=抬脚尖）, toe=脚趾留在地上, kd=膝朝外), 'R':…}；arms: {'L':(上臂朝向, 前臂朝向, 前臂内旋度)}；clav 抬肩度"""
    p={'_move':np.array(move,float),'hips':hips,'spine':spine,'chest':chest,'neck':neck,'head':head,'clavL':rot(-Y,clav[0]),'clavR':rot(Y,clav[1])}; Rm,tm=fk(p); at=lambda b,x:Rm[BI[b]]@x+tm[BI[b]]
    for s in 'LR':
        sg=1 if s=='L' else -1; f=dict(d=(0,0,0),yaw=0,hl=0,toe=1,kd=0,**{}); f.update((feet or {}).get(s,{})); h,k,a,bl=HD['thigh'+s],HD['shin'+s],HD['foot'+s],HD['toe'+s]; R3=rot(Z,sg*f['yaw'])@rot(X,f['hl']); heel=np.array([a[0],HI0[HI0[:,2]<.03][:,1].max()-.012,0.]); pv=np.array([bl[0],bl[1],0.]) if f['hl']>=0 else heel; A=pv+R3@(a-pv)+np.array(f['d'])
        H_=at('hips',h); l1,l2=np.linalg.norm(k-h),np.linalg.norm(a-k); D=A-H_; d=min(np.linalg.norm(D),(l1+l2)*.9998); u=un(D); c=np.clip((l1*l1+d*d-l2*l2)/(2*l1*d),-1,1); kd=np.radians(f['kd']); fw=np.array([np.sin(kd)*sg,-np.cos(kd),0]); fw=un(fw-u*(fw@u)); K=H_+u*l1*c+fw*l1*np.sqrt(1-c*c)
        R1=_al(k-h,K-H_); R2=_al(a-k,H_+u*d-K); T0=un(h-a)                  # 大腿、小腿的膝轴对齐：各自绕自己的轴转到膝朝前
        def face(R_,ax): x=R_@np.array([0,-1.,0]); ax=un(ax); x=un(x-ax*(x@ax)); w=un(fw-ax*(fw@ax)); return rot(ax,np.degrees(np.arctan2(np.cross(x,w)@ax,x@w)))@R_
        R1,R2=face(R1,K-H_),face(R2,H_+u*d-K); Rp=Rm[BI['hips']]; p['thigh'+s]=Rp.T@R1; p['shin'+s]=R1.T@R2; p['foot'+s]=R2.T@R3; p['toe'+s]=rot(X,-max(0,f['hl'])*f['toe'])
        if arms and s in arms:
            up,fo,tw=arms[s]; m=np.array([sg,1,1]); up,fo=np.array(up,float)*m,np.array(fo,float)*m; sh,el_,wr=HD['uarm'+s],HD['farm'+s],HD['hand'+s]; R1=rot(up,sg*tw*.4)@_al(el_-sh,up); R2=rot(fo,sg*tw)@_al(wr-el_,fo); p['uarm'+s]=Rm[BI['clav'+s]].T@R1; p['farm'+s]=R1.T@R2
        p.update({b[:-1]+s:(r if s=='L' else mir(r)) for b,r in (fingers or SOFT).items()})
    return p
YY=lambda d:rot(np.array([0,1.,0]),d)
# 待机三式：照 形体3/out/3_自然站姿.png（形体3/工具/姿势.py 的同一组数）
IDLE={'待机1 安静站着':body(move=(0,.002,-.001),head=rot(X,2),clav=(-5,-5),arms={s:((.22,.06,-1),(.080,-.17,-1),0) for s in 'LR'}),
 '待机2 重心在左腿':body(move=(.030,.004,-.004),hips=rot(Z,5)@YY(-5.5),spine=YY(4),chest=rot(Z,-6)@YY(4),neck=YY(-1.5),head=YY(-3)@rot(Z,-6)@rot(X,3),clav=(-5,-5),feet={'L':dict(d=(-.018,.006,0),yaw=3,kd=4),'R':dict(d=(-.030,-.045,0),yaw=14,kd=12)},arms={'L':((.19,.06,-1),(.09,-.20,-1),0),'R':((.26,.04,-1),(.10,-.20,-1),0)}),
 '待机3 重心在右腿':body(move=(-.028,.004,-.004),hips=rot(Z,-7)@YY(5),spine=YY(-3.5),chest=rot(Z,7)@YY(-3.5),neck=YY(1.5),head=YY(5)@rot(Z,10)@rot(X,5),clav=(-5,-5),feet={'R':dict(d=(.016,.004,0),yaw=2,kd=4),'L':dict(d=(.012,.040,0),yaw=12,kd=2)},arms={'L':((.17,.09,-1),(-.13,-.46,-.95),12),'R':((.18,.10,-1),(.03,-.17,-1),0)})}
P.update(IDLE); P['站']=IDLE['待机1 安静站着']
def flexof(p,s): return float(np.linalg.norm(rotvec(p['shin'+s])))
def tune(make,s,want):
    """调骨盆高度，让 s 那条腿的膝刚好弯 want 度"""
    lo,hi=-.05,.02
    for _ in range(26): m=(lo+hi)/2; lo,hi=(m,hi) if flexof(make(m),s)>want else (lo,m)
    return make(lo)
# 走路两个关键姿势：前脚跟落地时前腿几乎伸直（膝 7 度）；过步时支撑腿几乎伸直（6 度）
P['迈步']=tune(lambda z:body(move=(0,.004,z),hips=rot(Z,-6)@rot(X,2),spine=rot(Z,4),chest=rot(Z,8),head=rot(Z,-5),clav=(-5,-5),feet={'L':dict(d=(-.006,-.185,0),hl=-16,yaw=4),'R':dict(d=(.006,.185,0),hl=34,yaw=4)},arms={'L':((.17,.34,-1),(.05,.10,-1),0),'R':((.17,-.28,-1),(.0,-.62,-1),0)}),'L',7)
P['过步']=tune(lambda z:body(move=(.014,.0,z),hips=rot(X,2),spine=rot(X,1),clav=(-5,-5),feet={'L':dict(d=(-.012,0,0),yaw=4),'R':dict(d=(.008,.075,.060),hl=30,toe=.2,yaw=3)},arms={'L':((.18,.02,-1),(.05,-.24,-1),0),'R':((.18,.05,-1),(.05,-.20,-1),0)}),'L',6)
P['弯腰']=body(move=(0,.085,-.006),hips=rot(X,32),spine=rot(X,24),chest=rot(X,16),neck=rot(X,-6),head=rot(X,-14),feet={s:dict(yaw=4) for s in 'LR'},arms={s:((.10,-.10,-1),(.0,-.22,-1),0) for s in 'LR'})
_ag=dict(L=((.17,-.17,-1),(-.16,-1,-.42),45),R=((.17,-.17,-1),(-.16,-1,-.42),45))
P['坐']=body(move=(0,.349,-.364),hips=rot(X,4),spine=rot(X,-3),chest=rot(X,1),head=rot(X,3),clav=(-5,-5),feet={s:dict(d=(-.016,-.010,0) if s=='L' else (.016,-.010,0),kd=-2) for s in 'LR'},arms=_ag)      # 形体4/工具/姿势.py 的 坐
_h=reach((.0572,.1072,.5256),(.75,.45,-.75),(-.12,-1,0),(.10,-.1,1),{k:P['坐'][k] for k in('_move','hips','spine','chest')},cu=-5); _h.update(hand([[18,20.2,11.3],[10,13,8.5],[8,11.2,7.8],[12,14.8,9.2]],[10.4,0,-6,6,8],(-2,0,2,5))); P['坐'].update(both(_h))      # 手平放在腿上：指肚、掌根离皮肤 1 到 4 毫米，不陷进去
P['蹲']=body(move=(0,.105,-.455),hips=rot(X,26),spine=rot(X,18),chest=rot(X,12),neck=rot(X,-12),head=rot(X,-18),feet={s:dict(yaw=9,hl=22,kd=13,d=((.012 if s=='L' else -.012),.0,0)) for s in 'LR'},arms={s:((.34,-.62,-.72),(-.10,-1,-.42),30) for s in 'LR'},clav=(0,0))      # 膝分开、上身前倾，前臂搭在膝上，手自然垂在两膝前面
P['踮脚']=body(move=(0,-.030,.050),feet={s:dict(hl=38,yaw=3) for s in 'LR'},arms={s:((.18,.04,-1),(.05,-.15,-1),0) for s in 'LR'},clav=(-4,-4))
def behind():
    """背手：右手垂在身后，左手握住右手腕"""
    b=body(move=(0,-.004,0),hips=rot(X,-1),spine=rot(X,-1),chest=rot(X,-3),head=rot(X,2),clav=(-4,-4)); yb=float(HI0[(abs(HI0[:,2]-.80)<.02)&(abs(HI0[:,0])<.05)][:,1].max())
    r=reach([.030,yb+.048,.800],(1,.75,0),(-.38,-.10,-1),(.25,1,-.15),b); r.update(SOFT); b.update(right(r)); l=reach([.052,yb+.066,.845],(1,.75,.05),(-.95,.05,-.42),(-.10,1,.10),b); l.update(grip('握手腕')); b.update(l); return b
if '握手腕' in PJ: P['背手']=behind()

def web_quat(r): C=np.array([[1.,0,0],[0,0,1],[0,-1,0]]); q=quat(C@r@C.T); return [round(float(x),5) for x in np.r_[q[1:],q[0]]]      # 网页坐标，x y z w
def save_idle():
    """tmp 外另存 待机姿势.json：每根骨相对静止的局部四元数（网页坐标），_move 是骨盆位移（米，网页坐标）"""
    json.dump({n:dict(move=web(p['_move']),bones={b:web_quat(r) for b,r in p.items() if b!='_move'}) for n,p in {**IDLE,**{k:P[k] for k in('迈步','过步','踮脚','坐','蹲','弯腰','背手') if k in P}}.items()},open(OD+'/待机姿势.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
if __name__=='__main__': save_idle()
