# FL_OUT=绑 或 绑旧  python 图.py 名   垂臂、弯肘 90、挥手，动画色，套代用短袖
import sys; sys.path.insert(0,'G:/Firelily_game/model3d/body3/bind')
from show import *; from poses import *; from poses import P as PP; from model import Model
M=Model(True); HWt=headw(); hn=vnormals(HP,np.where(HF<0,HF[:,:1],HF)); nm=sys.argv[1]
wave=body(move=(0,.002,-.001),head=rot(X,2),clav=(8,-5),arms={'L':((.80,-.22,-.50),(.30,-.16,1),-70),'R':((.22,.06,-1),(.080,-.17,-1),0)},fingers=hand([[4,6,4]]*4,[4,0,0,4,4]))
p90=body(move=(0,.002,-.001),clav=(-5,-5),arms={'L':((.20,.02,-1),(.12,-1,-.02),0),'R':((.22,.06,-1),(.080,-.17,-1),0)})
C=[('垂',PP['站'],[(0,0,(.12,0,1.0),.42,.70),(90,0,(0,0,1.0),.42,.70),(180,0,(.12,0,1.0),.42,.70)]),('弯90',p90,[(90,0,(0,-.08,1.05),.50,.50),(35,5,(.14,-.05,1.05),.50,.50)]),('挥',wave,[(0,0,(.22,0,1.18),.56,.60),(180,0,(.22,0,1.18),.56,.60)])]
J=[];R=[]
for n,p,V in C:
    X_,pn,on=M.pose(p); hp,hN=lbs(HP,HWt,p,N_=hn); f=TT+'g_%s_%s.npz'%(nm,n); scene(f,X_,PN=pn,ON=on,SB=M.A.get('SB'),BK=M.A.get('BK'),head=(hp,hN),hair=(lambda RT:(RT[0][BI['head']],RT[1][BI['head']]))(fk(p))); vs=[];r=[]
    for k,(y,pt,c,w,h) in enumerate(V): o=TT+'g_%s_%s%d.png'%(nm,n,k); vs.append(view(o,y,pt,c,w,h,900/h if h>.65 else 900/h)); r.append((o,n if k==0 else ''))
    J.append(dict(npz=f,style='toon',views=vs)); R+=r
render(J,1); sheet([R[:3]+R[3:5]],TT+'g1.png'); sheet([R[5:]],TT+'g2.png')
