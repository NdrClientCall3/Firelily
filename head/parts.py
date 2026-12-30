# 在低面上加的结构：眼缘厚度、口腔、耳朵。位置单位同 cage
import numpy as np, cage
from cage import EAR
R8=lambda x,y:(1300+x/8-1345, 600-(390+y/8))      # 耳朵放大图 8x -> f,Z
RING=['u','0','1','2','3','4','5','6','w']
def eye(T,Fc):
    for i in range(12):
        x,f,z=T['l%d'%i]; T['h%d'%i]=(x,f-1.6,z); T['g%d'%i]=(x+(x-86)*.03,f-9,z+(z-162)*.05)
    for a,b in ('lh','hg'):
        for i in range(12): j=(i+1)%12; Fc.append([a+str(i),a+str(j),b+str(j),b+str(i)])
def mouth(T,Fc):
    for k in RING:
        x,f,z=T['m0'+k]; up=k in 'u012'; dn=k in '456w'
        T['p1'+k]=(x,f-3,z); T['p2'+k]=(x*1.05,f-9,z+(1.5 if up else -1.5 if dn else 0)); T['p3'+k]=(x*1.05,f-30,z+(9 if up else -9 if dn else 0))
    for a,b in (('m0','p1'),('p1','p2'),('p2','p3')):
        for i in range(8): Fc.append([a+RING[i],a+RING[i+1],b+RING[i+1],b+RING[i]])
    z=T['p33'][2]; T['pcm']=(0,T['p3u'][1]-3,z); T['pc0']=(T['p30'][0],T['p30'][1]-3,z); T['pc1']=(T['p31'][0],T['p31'][1]-3,z)
    g=[['p3u','p30','p31','p32'],['pcm','pc0','pc1','p33'],['p3w','p36','p35','p34']]
    for a,b in zip(g,g[1:]):
        for i in range(3): Fc.append([a[i],a[i+1],b[i+1],b[i]])
# 耳朵各圈：顺序同 EAR = 前上 顶 后上 后 后下 下后 垂底 垂前 前下 前
E_O=[(665,300),(455,152),(225,255),(170,440),(245,695),(415,895),(615,962),(727,890),(716,765),(697,520)]
X_O=[155,168,176,179,174,155,140,130,138,147]
E_B=[(700,265),(470,215),(330,300),(310,450),(370,650),(480,800),(610,900),(742,915),(735,775),(716,530)]
E_I=[(600,365),(455,238),(345,290),(262,430),(320,655),(455,830),(615,885),(690,850),(664,742),(622,598)]
E_G=[(560,385),(462,275),(380,325),(300,440),(355,625),(470,772),(610,830),(662,800),(645,715),(612,570)]
E_A=[(545,440),(485,370),(420,415),(380,500),(405,620),(480,728),(590,778),(638,758),(628,700),(594,590)]
E_C=[(555,490),(508,455),(465,480),(447,535),(465,620),(515,690),(585,715),(615,700),(604,655),(574,580)]
# 各圈离耳平面的高低（10 个方向）
OI=[-1,-.5,-.5,-.5,-.5,-.8,-1,-1.2,1.,1.]
OG=[-7,-7.5,-7.5,-7.5,-6.5,-3.5,-2,-2.5,-4,-4]
OA=[-7,-4,-2,-1.5,-1.5,-1.5,-1,-4,-8,-8]
OC=[-10,-9,-7,-7,-9,-10,-9,-10,-12,-12]
def ear(T,Fc):
    O=np.array([(*R8(*p),) for p in E_O]); oc=O.mean(0); g=np.array([.3,1,1,1,1,1,1,.5,0,0])[:,None]; O=O+(O-oc)*np.array([.01,.0])*g; O=O+np.array([0,0,2.5,3,2,.5,0,0,0,0])[:,None]*np.array([1,0]); xo=np.array(X_O,float)-1
    keys=EAR+[k for k in ('ra','rb','W7','H3','W6','P11','P1t') if k in T]; q=np.array([T[r] for r in keys]); B=lambda f,z:np.stack([np.ones_like(f),f,z,f*f/50,z*z/50,f*z/50],-1); z0=140
    hp=np.linalg.lstsq(B(q[:,1],q[:,2]-z0),q[:,0],rcond=None)[0]; hd=lambda f,z:float(B(np.array(f,float),np.array(z-z0,float))@hp)   # 头侧面
    for i,h in ((8,.6),(9,.6),(7,1.4),(0,3)): xo[i]=hd(*O[i])+h
    pl=np.linalg.lstsq(np.c_[O,np.ones(10)],xo,rcond=None)[0]; at=lambda f,z:pl@np.array([f,z,1.])
    for i in range(10):
        f,z=O[i]; T['o%d'%i]=(xo[i],f,z); rg=np.array(T[EAR[i]])
        if i in(8,9):            # 前缘和脸连成一片
            for n,w in (('q',.35),('k',.7)): fb,zb=rg[1:]*(1-w)+O[i]*w; T['%s%d'%(n,i)]=(hd(fb,zb)+.3*w,fb,zb)
        else:
            fb,zb=R8(*E_B[i]); xb=hd(fb,zb)+.5; T['q%d'%i]=(xb,fb,zb); T['k%d'%i]=(xb+(xo[i]-xb)*.72-1.5,fb+(f-fb)*.86,zb+(z-zb)*.86)
        I_,A_,C_=[np.array(R8(*E[i])) for E in (E_I,E_A,E_C)]; G_=I_*.7+A_*.3
        for nm,p,o in (('i',I_,OI),('v',G_,OG),('a',A_,OA),('y',C_,OC)):
            x=at(*p)+o[i]
            if nm=='i': x=(hd(*p)+2.2) if i in(8,9) else xo[i]*.65+at(*p)*.35+o[i]
            T['%se%d'%(nm,i)]=(x,*p)
    for a,b in (('r','q'),('q','k'),('k','o'),('o','ie'),('ie','ve'),('ve','ae'),('ae','ye')):
        A=EAR if a=='r' else ['%s%d'%(a,i) for i in range(10)]; B=['%s%d'%(b,i) for i in range(10)]
        for i in range(10): Fc.append([A[i],A[(i+1)%10],B[(i+1)%10],B[i]])
    for n,p in (('yca',(530,560)),('ycb',(548,625))): f1,z1=R8(*p); T[n]=(at(f1,z1)-13,f1,z1)
    y=['ye%d'%i for i in range(10)]
    Fc+= [[y[0],y[1],'yca',y[9]],[y[1],y[2],y[3],'yca'],[y[9],'yca','ycb',y[8]],['yca',y[3],y[4],'ycb'],[y[8],'ycb',y[6],y[7]],['ycb',y[4],y[5],y[6]]]
def _seg(p,pts):
    d=1e9*np.ones(len(p)); t=np.zeros(len(p)); n=len(pts)-1
    for i in range(n):
        a,b=np.array(pts[i],float),np.array(pts[i+1],float); u=np.clip(((p-a)@(b-a))/((b-a)@(b-a)),0,1); q=np.linalg.norm(p-a-u[:,None]*(b-a),axis=1); k=q<d; d[k]=q[k]; t[k]=(i+u[k])/n
    return d,t
# 耳朵里的起伏：(折线, 宽, 起点高, 终点高)，单位：耳朵放大图像素 / 参考像素
EARSHAPE=[([(650,420),(590,428),(520,455),(455,510)],48,15.,4.),      # 耳轮脚：从耳轮前端横插进耳甲
 ([(465,335),(485,385),(540,395)],40,-4,-4),                        # 三角窝
 ([(395,430),(400,560),(445,680),(540,760),(620,775)],38,2.4,3.),   # 对耳轮到对耳屏
 ([(545,565),(565,640),(600,690)],48,-6,-6),                        # 耳甲腔
 ([(668,560),(655,610),(662,665)],44,7.,3.)]                       # 耳屏
def ear_detail(names,P):
    P=P.copy(); k=np.array([any(x.startswith(t) for t in ('ie','ve','ae','ye','yc')) or ('F:' in x and any(t in x for t in ('ve','ae','ye','yc'))) for x in names]); q=np.stack([(P[:,1]+45)*8,(210-P[:,2])*8],1)
    for pts,w,h0,h1 in EARSHAPE:
        d,t=_seg(q[k],pts); P[k,0]+=np.exp(-(d/w)**2)*(h0+(h1-h0)*t)
    return P
def build(low_names,low_P,mouth_on=True,ear_on=True,eye_on=True):
    """在已拟合的低面上加件，返回 names,P,F,cen"""
    T={n:tuple(p) for n,p in zip(low_names,low_P)}; Fc=[list(f) for f in cage.Fc]
    if eye_on: eye(T,Fc)
    if mouth_on: mouth(T,Fc)
    if ear_on: ear(T,Fc)
    else: Fc+=cage.CAP
    names=[]
    for f in Fc:
        for v in f:
            if v not in names: names.append(v)
    I={n:i for i,n in enumerate(names)}; P=np.array([T[n] for n in names],float); F=cage.orient([[I[v] for v in f] for f in Fc],P)
    return names,P,F,[i for i in range(len(names)) if abs(P[i,0])<1e-9]
