# 骨头形体：掌骨、指骨是两头大中间细的长骨，腕骨八块用小椭球，按 X 光的位置摆
import numpy as np, 解剖 as A
def lathe(p,q,F,prof,flat=.85,n=12):
    """p→q 沿 F[:,0]；prof: [(t, 半径)]；flat 背掌方向压扁"""
    t0=(q-p)/np.linalg.norm(q-p); l=F[:,1]-t0*(F[:,1]@t0); l/=np.linalg.norm(l); d=np.cross(t0,l); P=[]; Fc=[]
    for t,r in prof:
        c=p+(q-p)*t; 
        for a in np.arange(n)*2*np.pi/n: P.append(c+l*np.cos(a)*r+d*np.sin(a)*r*flat)
    m=len(prof)
    for i in range(m-1):
        for j in range(n): Fc.append([i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j])
    P+= [p+(q-p)*prof[0][0],p+(q-p)*prof[-1][0]]; a,b=len(P)-2,len(P)-1
    for j in range(n): Fc.append([a,(j+1)%n,j]); Fc.append([b,(m-1)*n+j,(m-1)*n+(j+1)%n])
    return np.array(P),Fc
def ball(c,r,n=12,m=8):
    P=[];F=[]
    for i in range(1,m):
        u=np.pi*i/m
        for j in range(n): v=2*np.pi*j/n; P.append(np.array(c)+np.array(r)*[np.cos(u),np.sin(u)*np.cos(v),np.sin(u)*np.sin(v)])
    for i in range(m-2):
        for j in range(n): F.append([i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n])
    P+=[np.array(c)+[r[0],0,0],np.array(c)-[r[0],0,0]]; a,b=len(P)-2,len(P)-1
    for j in range(n): F.append([a,j,(j+1)%n]); F.append([b,(m-2)*n+(j+1)%n,(m-2)*n+j])
    return np.array(P),F
CARP={'舟骨':((592,1650),-3.5,(6.5,4.6,4.6)),'月骨':((452,1700),-1,(5,5.4,5)),'三角骨':((372,1635),-2.5,(5,4.3,4.2)),'豌豆骨':((335,1590),-9.5,(3.6,3.2,3.2)),'大多角骨':((695,1555),-6,(4.6,5.6,4.6)),'小多角骨':((632,1520),-.5,(4,3.8,4)),'头状骨':((520,1560),0,(8.6,4.9,5)),'钩骨':((420,1525),-2.5,(6.6,4.8,5))}
WD={'食':(4.4,2.7,4.6),'中':(4.5,2.7,4.7),'无':(3.9,2.3,4.2),'小':(4.2,2.4,4.0),'拇':(4.8,3.4,4.8)}
def bones(R,carp=True):
    out=[]
    for k,(J,Fr) in R.items():
        b,w,h=WD[k]; nm=['掌骨','近节','中节','远节'] if k!='拇' else ['掌骨','近节','远节']
        for i,n in enumerate(nm):
            p,q=J[i].copy(),J[i+1].copy(); u=(q-p)/np.linalg.norm(q-p); s=[1,.86,.74,.64][i] if k!='拇' else [1,.90,.78][i]; last=i==len(nm)-1
            p=p+u*(1.0 if i==0 else 3.0*s); 
            if last: q=q-u*3.4; pr=[(0,b*s*.75),(.08,b*s*.98),(.2,b*s*.85),(.5,w*s*.72),(.78,w*s*.85),(.9,w*s*1.02),(.97,w*s*.85),(1,w*s*.45)]
            else: q=q+u*(1.9*s); pr=[(0,b*s*.8),(.05,b*s*1.0),(.13,b*s*.95),(.3,w*s*1.05),(.55,w*s),(.76,w*s*1.12),(.87,h*s*.95),(.94,h*s),(.985,h*s*.78),(1,h*s*.45)]
            out.append((f'{k}_{n}',*lathe(p,q,Fr[i],pr)))
    if carp:
        for n,(c,z,r) in CARP.items(): xy=A.px(c); out.append((n,*ball([xy[0],xy[1],z],r)))
        for n,c,r in (('桡骨远端',(565,1800),8.4),('尺骨远端',(335,1810),4.6)): xy=A.px(c); F=np.eye(3); e=np.array([xy[0]+2,xy[1],-1.]); out.append((n,*lathe(e-[26,0,0],e,F,[(0,r*.68),(.5,r*.75),(.85,r*1.0),(.96,r*.95),(1,r*.6)],.72)))
    return out
