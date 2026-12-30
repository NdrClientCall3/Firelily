# 骨架和权重：读 build.py 的 pkl，写 tmp/rig.npz（左右整体）、../rig/rig.json（网页坐标）。骨名父子照 ../rig/names.json
import sys,os,json,pickle; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H+'/tools')
import numpy as np, cc
d=pickle.load(open(H+'/tmp/%s.pkl'%(sys.argv[1] if len(sys.argv)>1 else 's11'),'rb')); J,TAG,R=d['J']['hand'],d['TAG'],d['REF']; V=d['V']; O,D_,w_,n_=d['J']['frame']
NM=json.load(open(H+'/../rig/names.json',encoding='utf8')); BN=[b for b in NM if not(b.startswith('hair') or b=='bang')]; PA={b:NM[b] for b in BN}
B={}                                                           # 骨 -> (head, tail)，Blender 坐标，左边
hy=lambda *p:np.array(p,float)
B['root']=(hy(0,0,0),hy(0,0,.12)); B['hips']=(hy(0,-.036,.800),hy(0,-.038,.925)); B['spine']=(hy(0,-.038,.925),hy(0,-.036,1.070)); B['chest']=(hy(0,-.036,1.070),hy(0,-.008,1.232))
B['neck']=(hy(0,-.008,1.232),hy(0,-.008,1.302)); B['head']=(hy(0,-.008,1.302),hy(0,-.012,1.600)); B['bowK']=(hy(0,-.108,1.165),hy(0,-.120,1.165)); B['bow']=(hy(0,-.120,1.165),hy(0,-.125,1.075))
sh=hy(.1085,-.007,1.2000); el=hy(*d['arm']['c'][0])+hy(0,-.0035,0); wr=O+n_*.001
B['clavL']=(hy(.018,-.030,1.222),sh); B['uarmL']=(sh,el); B['farmL']=(el,wr); B['handL']=(wr,(J['md'][0]+J['rg'][0])/2); B['ftwL']=(el*.5+wr*.5,wr)
for f in('ix','md','rg','lt','th'):
    p=[np.array(q) for q in J[f]]; n=J['n'][f]
    for k in range(3): p[k]=p[k]+n[k]*(.0010 if f!='th' else .0008)
    for k in range(3): B[f+'%dL'%(k+1)]=(p[k],p[k+1])
kn=hy(.0590,-.0340,.4530); an=hy(.0632,.0005,.0850); ba=hy(.0686,-.1120,.0170)
B['thighL']=(hy(.0690,-.0400,.7850),kn); B['shinL']=(kn,an); B['footL']=(an,ba); B['toeL']=(ba,hy(.0695,-.1600,.0120))
for k in range(8):                                              # 裙骨：0 正前，往她左边转
    a=k*np.pi/4; B['skirt%d'%k]=(hy(.098*np.sin(a),-.039-.075*np.cos(a),.938),hy(.175*np.sin(a),-.037-.145*np.cos(a),.640))
mir=lambda p:p*np.array([-1,1,1])
for b in BN:
    if b not in B: B[b]=tuple(mir(q) for q in B[b[:-1]+'L'])
W={}
def put(ids,w): 
    for i in ids if hasattr(ids,'__iter__') else [ids]: W[i]=dict(w)
S=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
# ---- 脖子、胸口皮肤 ----
for r_,w in zip(R['neck'],({'head':.18,'neck':.82},{'head':.10,'neck':.78,'chest':.12},{'neck':.58,'chest':.42},{'neck':.22,'chest':.78})): put(r_,w)
put(R['patch'],{'chest':1.}); put(R['patch'][:8],{'neck':.08,'chest':.92})
# ---- 短袖 ----
def trunk(z):                                                   # 躯干竖向
    c=S(z,.995,1.115); h=1-S(z,.935,1.010); return {'chest':c,'hips':h*(1-c),'spine':max(0,(1-c)*(1-h))}
def arm_mix(i,u,cl):                                            # u 上臂，cl 锁骨，其余躯干
    t=trunk(V[i][2]); w={k:v*(1-u-cl) for k,v in t.items()}; w['uarmL']=u; w['clavL']=cl; return w
for k,r_ in enumerate(R['collar']): 
    for i in r_: W[i]={'neck':.22,'chest':.78} if k==0 else {'neck':.06,'chest':.94} if k<3 else {'chest':1.}
for c,i in enumerate(R['yoke']): W[i]=arm_mix(i,0 if not 6<=c<=10 else .06,[0,0,0,.05,.15,.30,.45,.52,.55,.52,.45,.30,.15,.05,0,0,0][c])
for rows in(R['fr'],R['bk']):
    for q,row in enumerate(rows):
        for c,i in enumerate(row[:6]): W[i]=arm_mix(i,[0,0,0,.01,.05,.14][c]*(1-.05*q),[0,.02,.05,.10,.18,.24][c]*(1-.17*q))
for q,row in enumerate(R['rings']):
    for c,i in enumerate(row): x=np.exp(-((c-7)/2.2)**2); W[i]=arm_mix(i,[.10,.03,0,0,0,0][q]*x,0)
PSI=(np.arange(16)-2)*np.pi/8; top=(1+np.cos(PSI))/2             # 1 肩头，0 腋下
def sleeve(r_,uT,uB,cT,cB):
    for k,i in enumerate(r_): W[i]=arm_mix(i,uB+(uT-uB)*top[k],cB+(cT-cB)*top[k])
sleeve(R['ah'],.46,.30,.40,.04); sleeve(R['sleeve'][0],.74,.52,.20,.03); sleeve(R['sleeve'][1],.93,.80,.05,.01); sleeve(R['sleeve'][2],1.,.95,0,0)
for r_ in R['sleeve'][3:]: put(r_,{'uarmL':1.})
# ---- 手臂 ----
EW={.030:0,.047:.13,.061:.50,.075:.87}; HW={.194:.05,.2065:.22,.2165:.46}
for t,r_ in R['arm']:
    f=EW.get(t,0. if t<.04 else 1.); hw=HW.get(t,0.); tw=S(t,.080,.190)
    put(r_,{'uarmL':1-f,'farmL':f*(1-hw)*(1-tw),'ftwL':f*(1-hw)*tw,'handL':f*hw})
# ---- 手 ----
T=TAG['hand']; Pm=T['掌']; LB=['ix','md','rg','lt']
for i,k in T.items():
    if i=='掌': continue
    if k[0]=='p': W[i]={'handL':1.}
    elif k[0]=='m':
        w={'handL':0.}
        for f,s,fr in k[1]: u=S(s,-.0090,.0098); w[LB[f]+'1L']=w.get(LB[f]+'1L',0)+fr*u; w['handL']+=fr*(1-u)
        W[i]=w
    elif k[0]=='f':
        b=LB[k[1]]; j,kk=k[3]
        W[i]={b+'%dL'%(j+1):1.} if kk is None else {b+'%dL'%j:[.87,.5,.13][kk+1],b+'%dL'%(j+1):[.13,.5,.87][kk+1]}
    elif k[0]=='t':
        m=k[3]; W[i]=[{'handL':.18,'th1L':.82},{'th1L':.86,'th2L':.14},{'th1L':.52,'th2L':.48},{'th1L':.12,'th2L':.88},{'th2L':1.},{'th2L':.87,'th3L':.13},{'th2L':.5,'th3L':.5},{'th2L':.13,'th3L':.87}][m] if m<8 else {'th3L':1.}
    elif isinstance(k[0],tuple): W[i]={(LB[k[0][1]]+'3L') if k[0][0]=='f' else 'th3L':1.}
put(Pm['H0'],{'handL':.76,'ftwL':.24})
for i in Pm['A1']: W[i]={'handL':.95,'ftwL':.05}
th=lambda i,u:W.__setitem__(i,{'handL':1-u,'th1L':u})
for r_,ks in((Pm['A1'],{12:.08,13:.16,14:.14,15:.05,11:.03}),(Pm['A2'],{11:.10,12:.30,13:.42,14:.36,15:.12}),(Pm['RC'],{15:.05,16:.16,17:.42,19:.42,0:.13,1:.04}),(Pm['RD'],{15:.05,16:.16,17:.44,19:.42,0:.13,1:.04}),(Pm['RE'],{15:.02,16:.08,17:.30,18:.36,19:.24,0:.07})):
    for c,u in ks.items():
        if r_[c] is not None: th(r_[c],u)
# ---- 短裤 ----
# 大腿根：骨盆保住后面和底面，大腿骨带前面和侧面；过渡沿腹股沟斜线，前高后低
ZC=np.interp(np.arange(15),[0,3,5,7,9,11,14],[.842,.842,.832,.806,.768,.733,.733]); TW=lambda z,c:1-S(z,ZC[c]-.046,ZC[c]+.046)
for q,r_ in enumerate(R['shorts']):
    for c,i in enumerate(r_):
        u=float(TW(V[i][2],c)) if q>=4 else 0.
        W[i]={'hips':1-u,'thighL':u/2,'thighR':u/2} if c in(0,14) else {'hips':1-u,'thighL':u}
        if q<2: W[i]={'hips':.86,'spine':.14}
gc,gs=R['gusset']
for k in range(3): u=[.62,.52,.42][k]; W[gc[k]]={'hips':1-u,'thighL':u/2,'thighR':u/2}; W[gs[k]]={'hips':1-u,'thighL':u}
for q,r_ in enumerate(R['sleg']):
    for j,i in enumerate(r_):
        c=j+1 if j<13 else [12,7,2][j-13]; u=float(TW(V[i][2],c)); W[i]={'thighL':max(u,[.0,.80,1,1,1,1][q]),'hips':1-max(u,[.0,.80,1,1,1,1][q])}
KW={.5000:0.,.4780:.07,.4610:.30,.4430:.66,.4240:.93}
for z,r_ in R['leg']:
    k=KW.get(z,0. if z>.49 else 1.); a=.16 if z<.12 else 0; put(r_,{'thighL':1-k,'shinL':k*(1-a),'footL':k*a})
# ---- 脚 ----
for i,k in TAG['foot'].items():
    if k[0]=='foot': u=[.42,.70,.90,1.,1.,1.,1.,1.][k[1]]; W[i]={'footL':u,'shinL':1-u}
    elif k[0]=='ball': u=[.14,.50][k[1]]; W[i]={'footL':1-u,'toeL':u}
    elif k[0]=='root': W[i]={'footL':.16,'toeL':.84}
    else: W[i]={'toeL':1.}
# ---- 顶点属性：描边粗细、明暗偏置、后推 ----
TK=np.ones(len(V)); SB=np.full(len(V),.5); BK=np.ones(len(V))
def st(ids,t=None,b=None,k=None):
    for i in ids:
        if t is not None: TK[i]=t
        if b is not None: SB[i]=b
        if k is not None: BK[i]=k
st(R['collar'][0],0,.30); st(R['collar'][1],0,.38); st(R['neck'][3],0,.36); st(R['neck'][2],None,.30); st(R['neck'][0],None,0.); st(R['neck'][1],None,.05); st(R['patch'],1)
for r_ in R['sleeve'][-2:]: st(r_,0,.32)

for t,r_ in R['arm']: st(r_,0 if t<0 else None,.32 if t<0 else .40 if t<.035 else None)
for r_ in R['sleg'][-2:]: st(r_,0,.32)
st(R['gusset'][0]+R['gusset'][1],0,.30)
st([R['ah'][k] for k in(8,9,10,11,12)],.25); st([R['sleeve'][0][k] for k in(9,10,11)],.3); st([R['rings'][0][k] for k in(6,7,8)],.4)
for z,r_ in R['leg']: st(r_,0 if z>.665 else None,.32 if z>.665 else .40 if z>.635 else None)
for i,k in T.items():
    if i=='掌': continue
    TK[i]=1.; BK[i]=1.3
    if k[0]=='m' and len(k[1])>1: TK[i]=.15 if k[1][0][1]>.009 else .7; SB[i]=.42 if k[1][0][1]>.009 else .5
    elif k[0]=='f': 
        L_=np.array(J[LB[k[1]]]); tot=sum(np.linalg.norm(L_[q+1]-L_[q]) for q in range(3)); TK[i]=.95-.45*S(k[2],tot*.55,tot)
    elif k[0]=='t': TK[i]=1.-.5*S(k[2],.045,.082)
    elif isinstance(k[0],tuple): TK[i]=0; BK[i]=2
for i,k in TAG['foot'].items():
    if k[0]=='root': TK[i]=.35; SB[i]=.44
    elif k[0]=='toe': TK[i]=.85-.4*S(k[2],.5,1.) if k[2]!=.9 else 0
# ---- 整体（左右）----
mp0=d['map']; F=[[int(mp0[v]) for v in f] for f in d['F']]; n=len(set(v for f in F for v in f)); inv=np.zeros(n,int)
for i,m in enumerate(mp0): 
    if m>=0: inv[m]=i
P=d['P'][inv]; cen=[i for i in range(n) if abs(P[i,0])<1e-9]; idx,sg,G,mp=cc.mirror(n,F,cen); X=P[idx].copy(); X[:,0]*=np.where(sg==0,0,sg)
swap=lambda b:b[:-1]+('R' if b[-1]=='L' else 'L') if b[-1] in'LR' else b
WM=np.zeros((len(idx),len(BN))); bi={b:k for k,b in enumerate(BN)}
for v,(i,s) in enumerate(zip(idx,sg)):
    w=W[inv[i]]; w=sorted([(b,x) for b,x in w.items() if x>1e-4],key=lambda t:-t[1])[:4]; t=sum(x for _,x in w)
    for b,x in w: WM[v,bi[swap(b) if s<0 else b]]+=x/t
assert (WM>0).sum(1).max()<=4 and np.allclose(WM.sum(1),1)
nl=[];                                                           # 手指弯曲轴（往掌心为正），左手
AX={}
for f in('ix','md','rg','lt','th'):
    for k in range(3): t=J[f][k+1]-J[f][k]; t/=np.linalg.norm(t); AX[f+'%dL'%(k+1)]=-np.cross(t,J['n'][f][k])
cl=lambda a:a[inv][idx]
# 代理法线用的中线和内侧标记
CLA=np.array([np.mean([V[i] for i in r_],0) for _,r_ in R['arm']]); CLL=np.array([np.mean([V[i] for i in r_],0) for _,r_ in R['leg']]); CLS=np.array([np.mean([V[i] for i in r_],0) for r_ in [R['ah']]+R['sleeve'][:5]])
IN=np.zeros(len(V)); 
for r_ in R['collar'][:3]+R['sleeve'][-3:]+R['sleg'][-3:]+[g_ for g_ in R['gusset']]: IN[list(r_)]=1
for i,k in T.items():
    if i!='掌' and isinstance(k[0],tuple): IN[i]=2
np.savez(H+'/tmp/rig.npz',SHR=np.array([[mp0[i] for i in r_] for r_ in R['shorts']]),SLR=np.array([[mp0[i] for i in r_] for r_ in R['sleg']]),GUS=np.array([[mp0[i] for i in r_] for r_ in R['gusset']]),CLA=CLA,CLL=CLL,CLS=CLS,IN=cl(IN),TK=cl(TK),SB=cl(SB),BK=cl(BK),P=X,F=np.array(G),part=np.tile(d['part'],2),mat=np.tile(d['mat'],2),W=WM,bones=np.array(BN),parent=np.array([bi[PA[b]] if PA[b] else -1 for b in BN]),head=np.array([B[b][0] for b in BN]),tail=np.array([B[b][1] for b in BN]),half=n,idx=idx,sg=sg,axn=np.array(list(AX)),axv=np.array(list(AX.values())),hand=np.array([O,D_,w_,n_]))
web=lambda p:[round(float(p[0]),5),round(float(p[2]),5),round(float(-p[1]),5)]
json.dump({b:dict(parent=PA[b],head=web(B[b][0]),tail=web(B[b][1])) for b in BN},open(H+'/../rig/rig.json','w',encoding='utf8'),indent=1,ensure_ascii=False)
print('骨',len(BN),'点',len(X),'面',len(G),'每点最多骨数',(WM>0).sum(1).max())
