# 手势角度：在算好的手上解出来，指腹真碰上。写 poses.json（网页 export 认的 pose_*.json 同一种写法，也分开存一份到 tmp/）
from core import *; import core; from poses import hand,rot,AX,BK,TH,AL; from scipy.optimize import least_squares
FK=lambda p:fk(p); un=lambda v:v/np.linalg.norm(v)
def pts(p):
    """每根手指：指腹点、近中远节掌侧点、骨点"""
    Rm,tm=fk(p); o={}
    for f in('ix','md','rg','lt','th'):
        for k in(1,2,3):
            b=f+'%dL'%k; j=BI[b]; a=un(TL[b]-HD[b]); n=un(np.cross(a,AX[b])) ; d=cross_back(f,k); r=dict(ix=.0052,md=.0055,rg=.005,lt=.0042,th=.006)[f]*(1.1 if k==1 else 1 if k==2 else .8)
            for t,nm in((.55,'m'),(.62 if k==3 else .9,'e')): c=HD[b]*(1-t)+TL[b]*t; o[b[:3]+nm]=Rm[j]@(c-d*r*1.0)+tm[j]; o[b[:3]+nm+'b']=Rm[j]@c+tm[j]
        o[f+'n']=Rm[BI[f+'3L']]@cross_back(f,3)
    return o
def cross_back(f,k): b=f+'%dL'%k; a=un(TL[b]-HD[b]); return un(np.cross(AX[b],a))      # 指背方向
def clr(p,A,B,r):                                    # 两段骨头之间离得比两个半径近就罚
    d=[np.linalg.norm(p[a]-p[b]) for a in A for b in B]; return max(0,r-min(d))*40
def fit(f0,sp,free,goal,x0,lo,hi):
    def make(x): f=[list(q) for q in f0]; [f[i].__setitem__(j,x[k]) for k,(i,j) in enumerate(free)]; return f,x[len(free):]
    def res(x): f,th=make(x); q=pts(hand(f,th,sp)); return np.r_[goal(q),(np.asarray(x)-x0)*.0016]
    r=least_squares(res,np.array(x0,float),bounds=(lo,hi),diff_step=1e-3); f,th=make(r.x); return f,list(th),r
K=1000/4.
def pinch(q,w='ix'): return np.r_[(q['th3e']-q[w+'3e'])*K, (un(q['thn'])@un(q[w+'n'])+.75)*.8, clr(q,['th3mb'],[w+'3mb'],.012)]
def envelope(q): return np.r_[(q['th3e']-(q['ix3e']+q['ix3m'])/2)*K,(un(q['thn'])@un(q['ixn'])+.8)*.8]
def fist(q): return np.r_[(q['th3e']-(q['ix2m' 'b']+cb(q,'ix')*.0112))*K*.7, clr(q,['th3mb','th3eb','th2mb'],['ix2mb','ix2eb','md2mb','ix3mb','ix1eb'],.0118)]
def cb(q,f): return un(q[f+'2mb']-q[f+'2m'])         # 中节指背朝外
O={}
def put(n,f,sp,th): O[n]=dict(f={k:[sp[i],*[round(float(x),2) for x in f[i]]] for i,k in enumerate(('ix','md','rg','lt'))},th=[round(float(x),2) for x in th])
tl,th_=[-15,-45,-50,-20,-25],[75,45,45,75,80]
f,t,r=fit([[46,52,12],[34,38,20],[26,30,16],[20,24,14]],(2,0,-1,0),[(0,0),(0,1),(0,2)],pinch,[46,50,20,30,0,-10,5,5],[20,25,2]+tl,[75,80,45]+th_); put('捏合',f,(2,0,-1,0),t); print('捏合 指腹距离 mm %.2f'%(np.linalg.norm(r.fun[:3])*4))
f,t,r=fit([[42,55,20],[48,62,30],[52,66,34],[52,64,34]],(1,0,-1,-3),[(0,0),(0,1),(0,2)],envelope,[42,55,18,25,0,-10,5,5],[20,25,2]+tl,[75,80,45]+th_); put('捏信封',f,(1,0,-1,-3),t); print('捏信封 mm %.2f'%(np.linalg.norm(r.fun[:3])*4))
f,t,r=fit([[82,100,62],[84,102,64],[86,102,64],[86,100,62]],(3,0,-3,-7),[],fist,[25,-18,-15,45,30],tl,th_); put('握拳',f,(3,0,-3,-7),t); print('握拳 拇指离食指背 mm %.2f'%(np.linalg.norm(r.fun[:3])*4/.7))
put('半握',[[38,48,26],[42,52,28],[46,54,28],[48,52,28]],(2,0,-1,-4),[6,2,-10,12,14]); put('搭箱沿',[[10,68,18],[12,72,20],[12,72,20],[10,66,18]],(1,0,-1,-3),[0,4,-10,14,10]); put('握钥匙',[[52,74,34],[64,84,42],[70,88,44],[72,86,42]],(2,0,-3,-6),[36,-2,-14,14,20])
json.dump(O,open(OD+'/poses.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
for n in O: json.dump(O[n],open(TP+'/pose_%s.json'%n,'w',encoding='utf8'),ensure_ascii=False)
