# 一字带小皮鞋（原图 03：圆头、有厚度、清楚的鞋口、横过脚背的带子和扣、薄底、低跟）。硬面做法：鞋楦曲线放样，不贴着脚收。
# 只从脚量四样：长、宽、中线、脚踝位置；其余是鞋自己的造型。单位米，左脚，鞋尖朝 -Y。
import numpy as np
from pattern import resample
from collar import crv
G=dict(toe=.0125,heel=.0065,side=.0060,        # 鞋比脚大出来的：前、后、两侧
 sole=.0062,welt=.0024,heelh=.0125,spring=.0035, # 底厚、沿条、跟高（总）、鞋头微翘
 toeh=.0400,vamp=.0420,                        # 鞋头最高、鞋口前沿处高
 throat=.385,mid=.0400,back=.0560,             # 鞋口前沿在鞋长的位置；两侧最低处和后跟的高
 strap=.500,sw=.0125,st=.0024,n=48,k=9)        # 带子位置、宽、厚；一圈格数、鞋面层数
# 鞋底外形（半宽占最大宽的比例，沿鞋长 0 鞋尖→1 鞋跟）：外侧弧、内侧稍直
S_=np.array([0,.02,.06,.12,.20,.30,.42,.55,.68,.80,.90,.96,1]); WO=np.array([0,.40,.68,.88,.985,1.0,.93,.80,.74,.74,.66,.47,0]); WI=np.array([0,.40,.68,.87,.96,.96,.86,.71,.68,.72,.66,.47,0])
def sm(x): x=np.clip(x,0,1); return x*x*(3-2*x)
def measure(P):
    """脚：P 是左脚（含脚踝）的点"""
    f=P[P[:,2]<.05]; y0,y1=f[:,1].min(),f[:,1].max(); a=P[(P[:,2]>.075)&(P[:,2]<.105)]; w=lambda t:(lambda q:(q[:,0].min(),q[:,0].max()))(f[np.abs(f[:,1]-(y0+(y1-y0)*t))<.008])
    b,h=w(.30),w(.86); return dict(y0=y0,y1=y1,xb=sum(b)/2,xh=sum(h)/2,W=b[1]-b[0],ax=(a[:,0].min()+a[:,0].max())/2,ay=(a[:,1].min()+a[:,1].max())/2,ar=np.ptp(a[:,1])/2,aw=np.ptp(a[:,0])/2)
def outline(m,grow=0.,n=None):
    """鞋底轮廓：闭合曲线，从鞋尖经外侧到鞋跟再回来。返回点和每点的鞋长位置 t"""
    y0,y1=m['y0']-G['toe'],m['y1']+G['heel']; W=m['W']/2+G['side']; n=n or G['n']; d=np.linspace(0,1,400); t=.5-.5*np.cos(np.pi*d); from numpy import interp
    ku=lambda A:np.interp(t,S_,A); so,si=ku(WO),ku(WI); 
    for _ in range(14): so[1:-1]=.25*so[:-2]+.5*so[1:-1]+.25*so[2:]; si[1:-1]=.25*si[:-2]+.5*si[1:-1]+.25*si[2:]
    cx=m['xb']+(m['xh']-m['xb'])*sm((t-.30)/.55); y=y0+(y1-y0)*t; o=np.stack([cx+so*W,y],1); i=np.stack([cx-si*W,y],1); C=np.r_[o,i[::-1][1:-1]]; C=resample(np.r_[C,C[:1]],n)[:-1]
    if grow: g=np.roll(C,-1,0)-np.roll(C,1,0); g/=np.linalg.norm(g,axis=1)[:,None]; C=C+np.stack([-g[:,1],g[:,0]],1)*grow*-1
    return C,(C[:,1]-y0)/(y1-y0)
def loft(R,closed=True,flip=False):
    A=np.array(R); m,n=A.shape[:2]; I=np.arange(m*n).reshape(m,n); J=np.roll(I,-1,1) if closed else I[:,1:]; K=I if closed else I[:,:-1]; F=np.stack([K[:-1],J[:-1],J[1:],K[1:]],-1).reshape(-1,4); return A.reshape(-1,3),(F[:,::-1] if flip else F)
def frame(C,closed):
    t=(np.roll(C,-1,0)-np.roll(C,1,0)) if closed else np.gradient(C,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; u=np.cross(t,np.array((0,.3,1.))); u/=np.linalg.norm(u,axis=1)[:,None]; return u,np.cross(t,u)
def cap(r,flip=False):
    n=len(r); F=[[r[k],r[(k+1)%n],r[n-2-k],r[n-1-k]] for k in range(n//2-1)]; F=np.array(F); return F[:,::-1] if flip else F
def topline(m,O,t):
    """鞋口：前沿是一段圆弧，往后略收着脚踝外侧走，后跟最高。每个轮廓点对应一个鞋口点"""
    y0,y1=m['y0']-G['toe'],m['y1']+G['heel']; L=y1-y0; th,bk=G['throat'],.975; a=np.arange(len(O))/len(O)*2*np.pi; c,s=np.cos(a),np.sin(a)           # 0 鞋尖，π 鞋跟
    u=th+(bk-th)*(.5-.5*np.sign(c)*np.abs(c)**.86); cx=m['xb']+(m['xh']-m['xb'])*sm((u-.30)/.55); wm=np.interp(u,[th,.50,.62,.78,.90,bk],[.0285,.0285,.0275,.0262,.0240,.0215])*(m['W']/.074)
    x=cx+wm*np.sign(s)*np.abs(s)**.72; z=np.interp(u,[th,th+.07,.56,.70,.84,bk],[G['vamp'],G['vamp']-.0035,G['mid']-.002,G['mid'],.0480,G['back']]); return np.stack([x,y0+L*u,z],1),u
def build(P,m=None,ray=None):
    """返回 {部件:(V,F,材质,细分)}"""
    m=m or measure(P); O,t=outline(m); n=len(O); out={}; o3=lambda q,z:np.c_[q,np.broadcast_to(z,(len(q),))]; gr=lambda g:outline(m,g)[0]; sp=G['spring']*np.clip((.24-t)/.24,0,1)**1.7
    # 鞋底：前掌薄底带微翘，后面一块低跟，跟口是一条直线
    hs=G['heelh']-G['sole']; up=hs*sm((t-.46)/.22)                                  # 脚心往后抬起来的量
    zb=sp+up; zt=zb+G['sole']; W=G['welt']; R=[o3(gr(W*.35),zb),o3(gr(W),zb+.0009),o3(gr(W),zt-.0008),o3(gr(W*.70),zt),o3(O,zt)]
    V,F=loft(R); F=np.r_[F,cap(np.arange(n),True)]; out['鞋底']=(V,F,'shoe',1)
    hb=.705; k=t>hb; q=gr(W*.6); idx=np.where(k)[0]; q=q[idx]; e0=q[0].copy(); e1=q[-1].copy(); nb=7; line=np.stack([e1+(e0-e1)*s_ for s_ in np.linspace(0,1,nb+1)[1:-1]]); loop=np.r_[q,line]; H=[o3(loop*(1)+(loop.mean(0)-loop)*.035,.0),o3(loop,.0012),o3(loop,hs+.0006)]; V,F=loft(H); out['鞋跟']=(V,np.r_[F,cap(np.arange(len(loop)),True)],'shoe',0)
    # 鞋面：从沿条直着起来，再圆着收进鞋口；鞋头鼓、有厚度
    M,u=topline(m,O,t)
    if ray:                                                     # 鞋口前半圈总要高过袜面一点，口沿才看得见
        hh=np.array([(lambda h_:h_[2] if h_ is not None else 0)(ray(np.array((M[i_,0],M[i_,1],.12)),np.array((0,0,-1.)))) for i_ in range(n)]); need=np.where(u<.50,np.maximum(0,hh+.0052-M[:,2]),0); need=np.minimum(need,.016)
        for _ in range(3): need=np.maximum(need,.25*(np.roll(need,1)+np.roll(need,-1))+.5*need)
        M[:,2]+=need
    K=G['k']; U=[]; front=sm((.46-t)/.30); 
    for j in range(K+1):
        s=j/K; b=1-(1-s)**np.interp(front,[0,1],[1.5,2.35]); h=(M[:,2]-zt); s_=s[...] if False else s
        hz=s**np.interp(front,[0,1],[1.35,1.75]); q=O*(1-hz)[:,None]+M[:,:2]*hz[:,None]; bul=.0016*np.sin(np.pi*min(1,s*1.25))*(1-front*.3)
        g=O-np.array([np.interp(t,[0,1],[m['xb'],m['xh']]),O[:,1]*.0+np.clip(O[:,1],O[:,1].min()+.05,O[:,1].max()-.035)]).T; g/=np.linalg.norm(g,axis=1)[:,None]; q=q+g*np.reshape(bul,(-1,1))
        z=zt+h*b; dome=front*(G['toeh']-M[:,2]+.0015)*np.sin(np.pi*np.clip(s,0,1))**1.0*.55; U.append(np.c_[q,z+dome])
    U=np.array(U)
    e=U[-1]; ce=np.array([np.interp(u,[0,1],[m['xb'],m['xh']]),np.clip(e[:,1],e[:,1].min()+.03,e[:,1].max()-.022)]).T; din=ce-e[:,:2]; din/=np.linalg.norm(din,axis=1)[:,None]+1e-9; I3=lambda a,b:np.c_[e[:,:2]+din*a,e[:,2]+b]
    V,F=loft(list(U)+[I3(.0010,.0006),I3(.0022,-.0004),I3(.0026,-.0050),I3(.0022,-.0160)]); out['鞋面']=(V,F,'shoe',1)
    # 鞋口滚边：一圈细圆条
    a=np.linspace(0,2*np.pi,7)[:-1]; out['滚边']=(*loft([np.c_[e[:,:2]+din*(.0006+.0014*np.cos(x)),e[:,2]+.0003+.0014*np.sin(x)] for x in a]+[np.c_[e[:,:2]+din*(.0006+.0014),e[:,2]+.0003]],flip=True),'shoe',1)
    # 带子：从内侧鞋帮外面出来，横过脚背，扣在外侧鞋帮上；是一条有厚度的硬皮带，不贴脚
    y0,y1=m['y0']-G['toe'],m['y1']+G['heel']; ys=y0+(y1-y0)*G['strap']; j=lambda sg:np.argmin(np.abs(M[:,1]-ys)+(np.sign(np.sin(np.arange(n)/n*2*np.pi))!=sg)*9); jo,ji=j(1),j(-1); lv=K-2; po,pi=U[lv,jo],U[lv,ji]; to,ti=e[jo],e[ji]; 
    # 绷紧的一条：脚背剖面、两边鞋口合在一起取上凸包，带子就搭在上面
    xs=np.linspace(ti[0]+.004,to[0]-.004,15); pz=[ray(np.array((x_,ys,.16)),np.array((0,0,-1.))) if ray else None for x_ in xs]; pt=[(ti[0]-.0016,ti[2]+.0022)]+[(x_,h_[2]+.0036) for x_,h_ in zip(xs,pz) if h_ is not None]+[(to[0]+.0016,to[2]+.0022)]; hl=[]
    for q_ in pt:
        while len(hl)>1 and (hl[-1][0]-hl[-2][0])*(q_[1]-hl[-2][1])-(hl[-1][1]-hl[-2][1])*(q_[0]-hl[-2][0])>=0: hl.pop()
        hl.append(q_)
    hl=np.array(hl); xa=np.linspace(hl[0,0],hl[-1,0],9); C=np.array([pi+(-.0004,0,-.0030)]+[(x_,ys,np.interp(x_,hl[:,0],hl[:,1])) for x_ in xa]+[po+(.0004,0,-.0030)]); c=crv(C[:,[0,2]],26,3); tg=np.gradient(c,axis=0); tg/=np.linalg.norm(tg,axis=1)[:,None]; nr=np.stack([-tg[:,1],tg[:,0]],1); nr*=np.sign(nr[len(nr)//2,1]); s=np.linspace(0,1,len(c)); hw=G['sw']/2*np.where(s>.93,np.sqrt(np.clip(1-((s-.93)/.07)**2,0.04,1)),1); lean=-.0035*np.sin(np.pi*s)          # 中间略往前
    pr=[(-1,.0),(-1,.55),(-.86,1),(.86,1),(1,.55),(1,.0)]; R=[np.c_[c[:,0]+nr[:,0]*b_*G['st'],ys+lean+hw*a_,c[:,1]+nr[:,1]*b_*G['st']] for a_,b_ in pr]; V,F=loft(R,False,True); r=len(c); ends=np.array([[r*q_+w_ for q_ in (0,1,4,5)] for w_ in(0,r-1)]+[[r*q_+w_ for q_ in (1,2,3,4)] for w_ in(0,r-1)]); out['带子']=(V,np.r_[F,ends[0:1],ends[1:2,::-1],ends[2:3],ends[3:4,::-1]],'shoe',0)
    # 画线：鞋口一圈、带子两条边（白鞋配白袜，交界处全靠这几条线分清）
    tube=lambda C_,r_,cl:loft([C_+np.stack([np.cos(x_)*u_+np.sin(x_)*w_ for u_,w_ in zip(*frame(C_,cl))])*r_ for x_ in np.linspace(0,2*np.pi,6)],closed=cl)
    out['线_鞋口']=(*tube(np.c_[e[:,:2]-din*.0007,e[:,2]+.0016],.00050,True),'mline',0)
    for q_,nm in((-1,'前'),(1,'后')): out['线_带'+nm]=(*tube(np.c_[c[:,0]+nr[:,0]*G['st'],ys+lean+hw*q_,c[:,1]+nr[:,1]*G['st']][1:-1],.00042,False),'mline',0)
    # 扣：圆角方框加一根横针，在外侧
    i=int(len(c)*.80); pc=np.r_[c[i,0]+nr[i,0]*(G['st']+.0006),ys+lean[i],c[i,1]+nr[i,1]*(G['st']+.0006)]; ex=np.r_[tg[i,0],0,tg[i,1]]; ey=np.array((0,1.,0)); en=np.r_[nr[i,0],0,nr[i,1]]; a=np.linspace(0,2*np.pi,17)[:-1]; sq=lambda r_:np.stack([np.sign(np.cos(a))*np.abs(np.cos(a))**.35*r_*.92,np.sign(np.sin(a))*np.abs(np.sin(a))**.35*r_*1.12],1); fr=lambda r_,h:pc+sq(r_)[:,:1]*ex+sq(r_)[:,1:]*ey+en*h
    out['扣']=(*loft([fr(.0072,0),fr(.0072,.0014),fr(.0050,.0014),fr(.0050,0)],flip=True),'buckle',0)
    w=.0007; B=[]; 
    for s1,h in((-1,0),(-1,.0016),(1,.0016),(1,0)): B.append([pc+ex*(-.0062)+ey*s1*w+en*h,pc+ex*.0062+ey*s1*w+en*h])
    out['扣针']=(*loft(np.array(B),False,True),'buckle',0); return out,m
def sock(P,m,ray,n=20,z1=.150,th=.0020):
    """短白袜：露在鞋口上面的一截，袜口一道宽边。往下塞进鞋里就停"""
    zz=[.022,.030,.040,.050,.060,.072,.086,.100,.114,.124,.133]; R=[]; D_=[]
    for z in zz:
        k=np.clip((.088-z)/.055,0,1); cy=m['ay']-.064*k**1.25; r=[]; dd=[]
        for a in np.arange(n)/n*2*np.pi:
            d=np.array((np.sin(a),-np.cos(a),.55*k*max(0,np.cos(a)))); d/=np.linalg.norm(d); c=np.array((m['ax']*(1-k*.6)+m['xb']*k*.6,cy,z)); h=ray(c+d*.10,-d); r.append((h if h is not None else c+d*.03)+d*(th+.0008)); dd.append(d)
        R.append(r); D_.append(dd)
    R=np.array(R); R0=R.copy(); D_=np.array(D_)
    for _ in range(4): R[1:-1]=.25*R[:-2]+.5*R[1:-1]+.25*R[2:]; R=.5*R+.25*(np.roll(R,1,1)+np.roll(R,-1,1)); g=((R0-R)*D_).sum(-1); R+=D_*np.maximum(g,0)[...,None]*.9
    def at(z): 
        r=[]; 
        for a in np.arange(n)/n*2*np.pi: d=np.array((np.sin(a),-np.cos(a),0)); c=np.array((m['ax'],m['ay'],z)); h=ray(c+d*.09,-d); r.append((h if h is not None else c+d*.03)+d*(th+.0008))
        r=np.array(r); return .5*r+.25*(np.roll(r,1,0)+np.roll(r,-1,0))
    e0,e1=at(z1-.018),at(z1); ot=lambda r,g:r+np.c_[(r[:,:2]-r[:,:2].mean(0))/np.linalg.norm(r[:,:2]-r[:,:2].mean(0),axis=1)[:,None],np.zeros(n)]*g
    B=[e0-(0,0,.0006),ot(e0,.0016)-(0,0,.0004),ot(e0,.0020)+(0,0,.0016),ot(e1,.0020)-(0,0,.0016),ot(e1,.0012),ot(e1,-.0008)+(0,0,.0001),ot(e1,-.0016)-(0,0,.0080)]; return loft(list(R)+B,flip=False)
