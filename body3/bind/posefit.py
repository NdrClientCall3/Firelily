# 手势角度：在算好的手上解出来，指腹真碰上。写 poses.json（网页 export 认的 pose_*.json 同一种写法，也分开存一份到 tmp/）
from core import *; import core; from poses import hand,rot,AX,BK,TH,AL; from scipy.optimize import least_squares
FK=lambda p:fk(p); un=lambda v:v/np.linalg.norm(v)
from posefit_pts import pts,cross_back
def clr(p,A,B,r):                                    # 两段骨头之间离得比两个半径近就罚
    d=[np.linalg.norm(p[a]-p[b]) for a in A for b in B]; return max(0,r-min(d))*40
from scipy.spatial.transform import Rotation as Ro; from poses import _al
CF=np.stack([AL,-TH,BK],1); T0=un(TL['th1L']-HD['th1L'])
def thumb5(y,p,tw,f1,f2):
    """拇指掌骨的朝向（手摊平、指尖朝前时：y 往小指侧偏，p 往掌心压，tw 绕自己转）和两节弯曲 → 网页那种五个角"""
    y,p=np.radians(y),np.radians(p); t=CF@np.array([np.cos(y)*np.cos(p),np.sin(y)*np.cos(p),-np.sin(p)]); M=CF.T@(rot(t,tw)@_al(T0,t))@CF; e=Ro.from_matrix(M).as_euler('XZY',degrees=True); return [e[0],e[1],-e[2],f1,f2]
t_=CF.T@T0; REST=(float(np.degrees(np.arctan2(t_[1],t_[0]))),float(np.degrees(np.arcsin(-t_[2])))); print('拇指静止朝向',np.round(REST,1))
WR=np.array([.05,.04,.08,.05,.06,.035,.06,.05])*.35
def fit(f0,sp,free,goal,x0,lo,hi):
    x0=np.array(x0,float); nf=len(free); w=WR[8-len(x0):]
    def make(x): f=[list(q) for q in f0]; [f[i].__setitem__(j,x[k]) for k,(i,j) in enumerate(free)]; return f,thumb5(*x[nf:])
    def res(x): f,th=make(x); return np.r_[goal(pts(hand(f,th,sp))),(np.asarray(x)-x0)*w]
    r=least_squares(res,np.clip(x0,np.array(lo)+.01,np.array(hi)-.01),bounds=(lo,hi),diff_step=1e-3); f,th=make(r.x); return f,list(th),r
K=1000/4.
cb=lambda q,f,k='2':un(q[f+k+'mb']-q[f+k+'m'])                      # 这节的指背朝外
def pinch(q): return np.r_[(q['th3e']-q['ix3e'])*K,(un(q['thn'])@un(q['ixn'])+.8)*1.2,clr(q,['th3mb','th2eb'],['ix3mb','ix2eb'],.0115)]
def envelope(q): return np.r_[(q['th3e']-(q['ix3e']+q['ix3m'])/2)*K,(un(q['thn'])@un(q['ixn'])+.85)*1.2,clr(q,['th3mb'],['ix3mb'],.0120)]
def fist(q):                                         # 拇指横压在食指、中指的中节上，盖住食指卷起来的洞
    t=q['md2mb']+cb(q,'md')*.0128; i=q['ix2mb']+cb(q,'ix')*.0135; return np.r_[(q['th3m']-t)*K*.6,(q['th2e']-i)*K*.45,(un(q['thn'])@cb(q,'md')-.8)*1.,clr(q,['th3mb','th3eb','th2mb','th2eb'],['ix2mb','ix2eb','md2mb','md2eb','ix3mb'],.0128)*1.5]
O={}
def put(n,f,sp,th): O[n]=dict(f={k:[sp[i],*[round(float(x),2) for x in f[i]]] for i,k in enumerate(('ix','md','rg','lt'))},th=[round(float(x),2) for x in th])
tl,th_=[-55,5,-62,-10,-12],[15,75,30,50,60]; F3=[(0,0),(0,1),(0,2)]
def go(n,f0,sp,goal,x0,lo,hi,free=F3): f,t,r=fit(f0,sp,free,goal,x0,lo+tl,hi+th_); put(n,f,sp,t); print(n,'残差',np.round(r.fun[:4],2),'食指',np.round(f[0]),'拇指',np.round(r.x[len(free):]))
go('捏合',[[46,58,26],[34,38,17],[29,35,15],[23,31,15]],(-1,0,3,8),pinch,[46,58,26,-16,40,-40,6,6],[34,20,5],[85,74,34])
go('捏信封',[[46,56,20],[50,58,28],[55,62,30],[56,62,30]],(0,0,0,1),envelope,[46,56,20,-16,42,-40,8,8],[30,20,4],[85,76,30])
go('握钥匙',[[50,64,26],[60,76,36],[66,80,38],[68,78,38]],(1,0,-2,-3),envelope,[50,64,26,-16,44,-38,14,14],[34,30,4],[82,86,36])
go('握拳',[[78,100,58],[82,99,57],[82,94,54],[82,88,54]],(0,0,-1,-3),fist,[-20,48,16,40,40],[],[],[])
th=lambda *q:thumb5(*q)
put('半握',[[38,48,24],[42,52,26],[45,54,26],[46,50,26]],(1,0,-1,-3),th(-26,34,-14,10,12)); put('搭箱沿',[[18,38,16],[26,44,18],[30,46,18],[30,42,18]],(-2,0,2,5),th(-24,34,-12,8,8)); put('扒箱沿',[[62,34,14],[64,38,15],[64,40,15],[60,38,15]],(-4,-1,2,6),th(-22,46,-24,8,12))
put('挥手',[[7,13,6],[6,13,7],[10,17,8],[13,21,10]],(-7,-1,4,11),th(-46,20,0,2,3)); put('握手腕',[[40,62,28],[46,66,30],[50,68,30],[50,64,30]],(0,0,0,-2),th(-20,50,-28,14,16))
json.dump(O,open(OD+'/poses.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
for n in O: json.dump(O[n],open(TP+'/pose_%s.json'%n,'w',encoding='utf8'),ensure_ascii=False)
