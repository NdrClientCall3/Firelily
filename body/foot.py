# 脚：小腿 16 边走到前掌，前掌上下各两处 1 变 3 成 24 边，五个趾都是八棱，关节加线，趾尖圆，有浅趾甲
# 尺寸量自 B_四视图（正面、正侧、背面）；流程照教程 1112–1640 秒
import numpy as np
from geo import sup,plate
TH=(np.arange(16)-2)*np.pi/8
#      背侧点(y,z)       底/跟侧点(y,z)   内x   外x   最宽处在背到底的比例
RING=[((-.0365,.0985),(.0320,.0930),.0518,.1068,.52),
      ((-.0420,.0880),(.0345,.0730),.0512,.1080,.50),
      ((-.0520,.0785),(.0400,.0480),.0522,.1078,.52),
      ((-.0640,.0725),(.0430,.0235),.0530,.1070,.58),
      ((-.0785,.0660),(.0310,.0020),.0532,.1085,.64),
      ((-.0925,.0588),(-.0010,.0004),.0522,.1125,.68),
      ((-.1045,.0510),(-.0400,.0030),.0500,.1180,.68),
      ((-.1135,.0425),(-.0760,.0016),.0474,.1228,.64)]
#     根 x,y        尖 x,y          半宽   根高   尖高
TOE=[(.0598,-.1240,.0622,-.1655,.0124,.0305,.0215),(.0797,-.1235,.0818,-.1635,.0075,.0270,.0165),(.0942,-.1200,.0964,-.1575,.0071,.0245,.0152),(.1077,-.1145,.1099,-.1492,.0067,.0222,.0142),(.1200,-.1065,.1214,-.1395,.0065,.0200,.0132)]
WX=[.0470]+[(TOE[i][0]+TOE[i][4]+TOE[i+1][0]-TOE[i+1][4])/2 for i in range(4)]+[.1266]
# 按原图 03 收窄：以踝中心为准横向 0.92，并跟着腿往里移；踝处前后厚也收
FX=lambda x:.0632+(x-.0793)*.92
RING=[((-.004+(a[0]+.004)*k,a[1]),(-.004+(b[0]+.004)*k,b[1]),FX(xi),FX(xo),m) for (a,b,xi,xo,m),k in zip(RING,(.86,.90,.94,.97,.99,1,1,1))]
RING[0]=RING[0][:2]+(RING[0][2]+.0018,RING[0][3]-.0018,RING[0][4])
TOE=[(FX(a),b,FX(c),d,e*.92,f_,g) for a,b,c,d,e,f_,g in TOE]; WX=[FX(x) for x in WX]
def build(N,ring,stage=10):
    tag={}
    def v(p,k,lim=.0030): i=N.v(p); N.lim[i]=lim; tag[i]=k; return i
    X,C=sup(TH,2.2); pr=ring; new=[]
    if stage>=10:
        for k,((yd,zd),(yb,zb),xi,xo,m) in enumerate(RING):
            cx=(xi+xo)/2; D=np.array([yd,zd]); B=np.array([yb,zb]); M=D*(1-m)+B*m; Q=[]
            for x,c in zip(X,C):
                p=M+(D-M)*c if c>0 else M+(B-M)*(-c); Q.append([cx+(xo-cx if x>0 else cx-xi)*x,p[0],p[1]])
            Q=np.array(Q); b=C<-.55
            if k>=4: Q[b,2]=np.maximum(Q[b,2]*.35,.0006)                              # 底面放平
            if k in(5,6): Q[11:14,2]+=[.0018,.0052,.0060] if k==6 else [.0010,.0034,.0042]   # 内侧足弓
            u=np.clip((Q[:,0]-xi)/(xo-xi),0,1); Q[:,1]+=[0,0,0,.001,.005,.010,.015,.019][k]*u; Q[:,2]-=[0,0,0,0,.002,.0045,.0070,.0085][k]*u**1.6*np.clip(C+.2,0,1)      # 前掌往外侧斜：外侧靠后、变低
            if k==0: Q[14:16,0]-=.0008
            if k==1: Q[13:16,0]-=[.0012,.0022,.0010]; Q[5:8,0]+=[.0002,.0010,.0008]    # 内踝高
            if k==2: Q[13:16,0]-=[.0006,.0012,.0002]; Q[5:8,0]+=[.0006,.0022,.0014]     # 外踝低一点、靠后
            if k in(1,2): Q[[8,12],0]+=np.array([-.0022,.0022]); Q[[8,12],1]-=.0010      # 跟腱两侧
            r=[v(p,('foot',k)) for p in Q]; new+=r; N.strip(pr,r,8,0,closed=True); pr=r
    # 趾根 24 点：D0..D10，外侧，P10..P0，内侧
    def web(i): return (TOE[i-1],TOE[i])
    D,Pp,S=[None]*11,[None]*11,{}
    for t,(x,y,_,_,a,hz,_) in enumerate(TOE): D[2*t+1]=v((x,y+.0015,hz+.0006),('root',t)); Pp[2*t+1]=v((x,y+.0040,.0008),('root',t))
    for e in range(6):
        x=WX[e]; y=TOE[0][1] if e==0 else TOE[4][1] if e==5 else (TOE[e-1][1]+TOE[e][1])/2; hz=(TOE[0][5] if e==0 else TOE[4][5] if e==5 else (TOE[e-1][5]+TOE[e][5])/2); ed=e in(0,5)
        D[2*e]=v((x+(.0022 if e==0 else -.0018 if e==5 else 0),y+(0 if ed else .0010),hz-(.0050 if ed else .0040)),('root',max(e-1,0))); S[2*e]=v((x-(.0004 if e==0 else 0),y-(0 if ed else .0016),.0120 if ed else .0105),('root',max(e-1,0))); Pp[2*e]=v((x+(.0026 if e==0 else -.0024 if e==5 else 0),y+.0030,.0028 if ed else .0034),('root',max(e-1,0)))
    R24=D+[S[10]]+Pp[::-1]+[S[0]]
    if stage>=10:
        # 前掌两圈 24 点：B1 紧挨第 8 圈，B2 在趾根前（跖趾关节）
        X0=np.array([N.V[i] for i in R24]); A=[pr[i] for i in(15,0,1,2,3,4,5,6,7,8,9,10,11,12,13,14)]; toB=[0,1,4,5,6,9,10,11,12,13,16,17,18,21,22,23]
        VA=np.array([N.V[i] for i in A]); E=np.zeros((24,3)); idx=np.array(toB); 
        for c in range(3): E[:,c]=np.interp(np.arange(24),np.r_[idx,24],np.r_[VA[:,c],VA[0,c]])
        def mix(w,up):
            Q=E*(1-w)+X0*w; Q[1:10,2]+=up*np.sin(np.linspace(.3,np.pi-.3,9)); Q[13:22,2]=np.maximum(np.minimum(Q[13:22,2],.0022),.0005); return Q
        B1=[v(p,('ball',0)) for p in mix(.40,.0012)]; B2=[v(p,('ball',1)) for p in mix(.74,.0012)]; new+=B1+B2
        for i in range(16):
            j=(i+1)%16; a,b=A[i],A[j]; bi,bj=toB[i],toB[j]
            if (bj-bi)%24==1: N.face(a,B1[bi],B1[bj],b,8,0); continue
            B=[B1[bi+q] for q in range(4)]; V=N.V; i1=v(V[a]*.30+V[b]*.12+V[B[1]]*.46+V[B[0]]*.12,('ball',0)); i2=v(V[b]*.30+V[a]*.12+V[B[2]]*.46+V[B[3]]*.12,('ball',0)); new+=[i1,i2]
            for q4 in((a,i1,i2,b),(a,B[0],B[1],i1),(i1,B[1],B[2],i2),(i2,B[2],B[3],b)): N.face(*q4,8,0)
        N.strip(B1,B2,8,0,closed=True); N.strip(B2,R24,8,0,closed=True)
    # 趾：近节收、关节略鼓、趾肚圆
    A8=(np.arange(8)-1)*np.pi/4
    ST=[(.26,.96,.93,0),(.44,.97,.95,1),(.56,1.03,1.0,1),(.70,1.02,.90,0),(.84,.98,.80,0),(.940,.80,.62,0),(.985,.50,.36,0)]
    for t,(x0,y0,x1,y1,a,h0,h1) in enumerate(TOE):
        rt=[D[2*t],D[2*t+1],D[2*t+2],S[2*t+2],Pp[2*t+2],Pp[2*t+1],Pp[2*t],S[2*t]]; big=t==0
        def at(u): 
            bow=0 if big else .0022*np.sin(np.pi*min(1,u/.8))                       # 小趾头中间拱起、趾尖下勾
            top=h0+(h1-h0)*u+bow; return np.array([x0+(x1-x0)*u,y0+(y1-y0)*u,0]),top
        for m,(u,ka,kh,_) in enumerate(ST):
            c,top=at(u); lo=.0006+(.0016 if m<2 else 0)+(.0030 if u>.98 else .0012 if u>.9 else 0); top=lo+(top-lo)*{5:.86,6:.62}.get(m,1); zc=(top*.46+lo*.54); Q=[]
            xx,cc=sup(A8,2.25)
            for q,(sx,sc) in enumerate(zip(xx,cc)): Q.append((c[0]+sx*a*ka,c[1]-(0 if sc>0 else -.0010*(u>.9)),zc+(sc*(top-zc) if sc>0 else sc*(zc-lo))))
            r=[v(p,('toe',t,u),.0022 if u<.98 else .0006) for p in Q]; SEC=(xx,cc) if m==0 else SEC; H_=[] if m==0 else H_; H_.append((u,a*ka,zc,top,c[0]))
            if stage>=10 or m: N.strip(rt,r,8,0,closed=True)
            rt=r
        r=rt; N.face(r[1],r[0],r[7],r[2],8,0); N.face(r[2],r[7],r[6],r[3],8,0); N.face(r[3],r[6],r[5],r[4],8,0)
        if stage>=10:                                                              # 趾甲
            G=[]; M_=[]; HH=np.array(H_)
            for u in(.735,.845,.935):
                aa,zc,top,cx=[np.interp(u,HH[:,0],HH[:,k]) for k in(1,2,3,4)]; row=[]; nn=[]
                for x in(-48,0,48):
                    A_,C_=sup(np.array([np.radians(x)]),2.25); n=np.array([np.sin(np.radians(x)),-.25 if u>.9 else 0,np.cos(np.radians(x))]); n/=np.linalg.norm(n); nn.append(n)
                    row.append(np.array([cx+A_[0]*aa,y0+(y1-y0)*u-(.0008*(1 if u>.9 else -1 if u<.8 else 0) if x==0 else 0),zc+C_[0]*(top-zc)])+n*(.0007+.0004*(x==0)))
                G.append(row); M_.append(nn)
            plate(N,lambda p:v(p,('toe',t,.9),.0006),G,M_,8,.0010)
    # 脚面抹柔（连同小腿最下一圈）
    if stage>=10:
        new=new+list(ring)
        nb={i:set() for i in new}; LZ={i:N.V[i].copy() for i in ring}
        for f in N.F:
            for a,b in zip(f,f[1:]+f[:1]):
                if a in nb: nb[a].add(b)
                if b in nb: nb[b].add(a)
        for it in range(7):
            for lam in(.45,-.47):
                q={i:N.V[i]+lam*(np.mean([N.V[j] for j in nb[i]],0)-N.V[i]) for i in new}
                for i,p in q.items(): N.V[i]=p
        for i in new: N.V[i][2]=max(N.V[i][2],.0005)
    return tag
