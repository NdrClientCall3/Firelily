# 火莉莉素体：低面控制网。用法 python build.py 步数 输出.npz  （步数 1 脖子 2 躯干 3 胯腿 4 手臂）
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H+'/tools')
import numpy as np
from geo import *; import ref_lines as rl
STEP=int(sys.argv[1]); OUT=sys.argv[2]; FLEX_=sys.argv[3] if len(sys.argv)>3 else 'rest'
N=Net(); sin,cos,pi=np.sin,np.cos,np.pi
# ---------- 坐标表（米；x 她的左，y 负为前，z 上） ----------
COLLAR_IN =[(0,(0.0,-.0790,1.2365)),(4,(.0400,-.0600,1.2475)),(8,(.0588,-.0130,1.2695)),(12,(.0405,.0275,1.2775)),(16,(0,.0380,1.2775))]      # 领口内沿：列号 -> 点
COLLAR_OUT=[(0,(0.0,-.0895,1.2215)),(4,(.0495,-.0700,1.2345)),(8,(.0720,-.0130,1.2690)),(12,(.0495,.0340,1.2720)),(16,(0,.0448,1.2685))]      # 领圈下沿
NECK_LOW  =[(0,(0.0,-.0675,1.2300)),(4,(.0360,-.0525,1.2380)),(8,(.0530,-.0110,1.2545)),(12,(.0355,.0268,1.2600)),(16,(0,.0340,1.2580))]      # 脖子皮肤的下边
YOKE      =[(0,(0.0,-.0955,1.2000)),(3,(.0510,-.0875,1.2065)),(6,(.0885,-.0560,1.2350)),(8,(.0975,-.0105,1.2575)),(10,(.0900,.0270,1.2500)),(13,(.0540,.0440,1.2390)),(16,(0,.0490,1.2370))]
ARMHOLE=[(.1220,-.0495,1.2230),(.1260,-.0295,1.2385),(.1282,-.0070,1.2440),(.1255,.0150,1.2385),(.1215,.0320,1.2225),                     # 上边 5 点（列 6..10）
 (.1155,.0395,1.2000),(.1090,.0420,1.1740),(.1035,.0405,1.1470),(.0995,.0355,1.1220),(.0972,.0285,1.0990),(.0965,-.0060,1.0920),(.0972,-.0490,1.0990),(.0995,-.0575,1.1220),(.1035,-.0625,1.1470),(.1090,-.0625,1.1740),(.1155,-.0590,1.2000)]
CF=[(1.198,-.1030),(1.180,-.1110),(1.160,-.1185),(1.140,-.1250),(1.118,-.1305),(1.095,-.1350)]                                             # 前中线 z,y
CB=[(1.236,.0545),(1.214,.0580),(1.190,.0600),(1.165,.0605),(1.140,.0590),(1.115,.0560),(1.093,.0530)]
# 躯干圈：z, 半宽, 前y, 最宽处y, 后y, 方圆
SHIRT=[(1.066,.0972,-.1138,-.014,.0425,2.5),(1.035,.0968,-.1148,-.022,.0410,2.5),(1.005,.0968,-.1155,-.029,.0400,2.5),(.982,.0985,-.1165,-.034,.0405,2.5),(.966,.0985,-.1160,-.037,.0400,2.5),(.9565,.0940,-.1115,-.038,.0350,2.5)]
BAND=[(.9535,.0952,-.1115,-.039,.0340,2.4),(.9500,.0968,-.1130,-.039,.0355,2.4),(.9290,.0972,-.1135,-.038,.0355,2.4),(.9250,.0960,-.1120,-.037,.0350,2.4)]
SHORT=[(.9120,.1030,-.1135,-.036,.0425,2.35),(.8780,.1115,-.1140,-.034,.0530,2.35),(.8380,.1185,-.1145,-.031,.0625,2.4),(.7980,.1232,-.1145,-.029,.0660,2.55),(.7600,.1262,-.1142,-.029,.0635,2.7)]
# 裤管圈：z, 内x, 外x, 前y, 后y, 方圆
SLEG=[(.7250,.0024,.1286,-.1135,.0580,3.0),(.6950,.0021,.1312,-.1125,.0525,3.0),(.6670,.0020,.1334,-.1118,.0488,2.8),(.6600,.0026,.1332,-.1110,.0482,2.8)]
SLEG_IN=[(.6610,.0052,.1302,-.1080,.0426,2.8),(.6860,.0070,.1275,-.1055,.0400,2.6)]
SPLIT={.8380:(.20,-.1138,.0622,0),.7980:(.55,-.1118,.0645,.001),.7600:(1.,-.1040,.0585,.004)}      # 裤子分腿处：z -> 混合、前中y、后中y、中缝下落
LEG_Z=[.6900,.6480,.5900,.5400,.5000,.4780,.4610,.4430,.4240,.4020,.3700,.3300,.2850,.2250,.1650,.1150]
SHX=-.0150; CUFF_C=np.array([.1555,-.0085,1.0790]); CUFF_D=np.array([.46,0,-.888])                                                                    # 袖口中心、方向
ARM_T=[-.036,-.004,.030,.047,.061,.075,.097,.135,.172,.194,.2065,.2165]                                                                     # 手臂圈在中线上的位置
ARM_Y=[(1.10,-.0070,.0298),(1.06,-.0075,.0290),(1.02,-.0068,.0268),(1.00,-.0068,.0258),(.965,-.0105,.0262),(.93,-.0185,.0250),(.88,-.0275,.0222),(.846,-.0335,.0194),(.82,-.037,.0190)]   # z, 中心y, 前后半厚
def curve(T,n=17):
    from scipy.interpolate import CubicSpline as CS
    c=[t[0] for t in T]; Q=np.array([t[1] for t in T]); o=np.zeros((n,3))
    for a,bc in((0,((2,0),(2,0))),(1,((1,0),(1,0))),(2,((1,0),(1,0)))): o[:,a]=CS(c,Q[:,a],bc_type=bc)(np.arange(n))
    o[0,0]=o[-1,0]=0; return o
SK,TOP,BOT=0,1,2
# ---------- 1 脖子：从头的断口往下，32 点一圈（半边 17） ----------
d=np.load(H+'/tmp/neck.npz'); R0,U0=d['R'],d['U']; D=R0-U0; D/=np.linalg.norm(D,axis=1,keepdims=True)
low=curve(NECK_LOW); r0=N.ring(R0,fix=True)
R1=R0+D*.0060
r1=N.ring(R1,fix=True); w=.55; mid=R1*(1-w)+low*w; k=np.arange(17)/16*pi
mid[:,2]=R1[:,2]*(1-w)+low[:,2]*w-.0015*sin(k)          # 斜方肌往外走的凹弧
mid[:,:2]+= (R1[:,:2]-low[:,:2])*.16*sin(k)[:,None]
# 锁骨：很浅的起伏
kk=np.arange(17); low[:,1]+=.0012*np.exp(-(kk/1.3)**2)-.0016*np.exp(-((kk-3.2)/1.2)**2); low[:,2]+=.0005*np.exp(-((kk-3.2)/1.2)**2)
mid[:,1]+=.0050*np.exp(-(kk/3.2)**2)
r2=N.ring(mid); r3=N.ring(low)
N.strip(r0,r1,9,SK); N.strip(r1,r2,9,SK); N.strip(r2,r3,9,SK)
# 胸口一小片皮肤（part 10，平时隐藏，换水手服时显示）：从脖子下边往下 5 厘米，平顺
if STEP>=11:
    pv=r3[:8]
    for q,(dz,dy) in enumerate(((.017,.0085),(.034,.0160),(.050,.0225))):
        k_=np.arange(8)/7; Q=low[:8].copy(); nar=1-.07*(q+1); Q[:,0]*=nar; Q[:,1]=low[0,1]-dy+(Q[:,1]-low[0,1])*(1-.24*(q+1))*1.0; Q[:,2]=Q[:,2]*(1-(q+1)/3)+low[0,2]*(q+1)/3-dz*(1-.25*k_**2); Q[0,0]=0
        r_=N.ring(Q); N.strip(pv,r_,10,SK); pv=r_
NF=len(N.F); REF=dict(neck=[r0,r1,r2,r3],patch=[] if STEP<11 else list(range(r3[-1]+1,len(N.V))),leg=[],arm=[],sleeve=[],shorts=[],sleg=[])
# ---------- 2 躯干：短袖 ----------
if STEP>=2:
    ci=curve(COLLAR_IN); co=curve(COLLAR_OUT); th=ci-low; tk=ci-low; cin=low+tk*.10; cin[:,:2]-=(cin[:,:2]-[0,-.012])*.035
    out=co-ci; out/=np.linalg.norm(out,axis=1,keepdims=True)
    rim=ci+out*.0032+[0,0,.0008]; c0=N.ring(cin); c1=N.ring(ci); c2=N.ring(rim); c3=N.ring(co)
    # 领圈和衣身之间一道浅缝：缝处略低，两侧各一圈
    c4=N.ring(co+out*.0030-[0,0,.0004]); yk=curve(YOKE); 
    N.strip(c1,c0,1,TOP); N.strip(c1,c2,1,TOP,flip=True); N.strip(c2,c3,1,TOP,flip=True); N.strip(c3,c4,1,TOP,flip=True)
    N.F=[f if i<NF else f[::-1] for i,f in enumerate(N.F)]       # 领子的面统一朝外（下面再校验）
    y=N.ring(yk); N.strip(c4,y,1,TOP)
    ah=N.ring(ARMHOLE); A=np.array(ARMHOLE)
    def panel(front):
        """前后片：从育克到腋下，6 列；返回每行点号（中线 → 袖窿边）"""
        rows=[]; C=CF if front else CB[:0]+[(1.236,.0490),(1.212,.0505),(1.188,.0508),(1.163,.0500),(1.138,.0485),(1.115,.0465),(1.096,.0445)]
        C=CF if front else C[1:]
        for k in range(6):
            zc,yc=C[k]; e=[0,15,14,13,12,11][k] if front else [4,5,6,7,8,9][k]; E=A[e]; pts=[]
            if front and k==0: zc,yc=1.1770,-.1120
            if front and k>0: zc,yc=[(1.161,-.1180),(1.144,-.1238),(1.127,-.1285),(1.110,-.1322),(1.093,-.1355)][k-1]
            for i in range(6):
                t=i/6; x=E[0]*(t+.035*sin(pi*t)); q=x/E[0]; pts.append((x,yc+(E[1]-yc)*q**([2.2,2.5,2.7,2.9,3.1,3.3][k]),zc+(E[2]-zc)*(q**2.0)))
            pts[0]=(0,yc,zc); rows.append(N.ring(pts)+[ah[e]])
        return rows
    fr=panel(True); bk=panel(False)
    N.strip(y[:7],fr[0],1,TOP); N.strip(y[6:11],ah[:5],1,TOP); N.strip(y[10:],bk[0][::-1],1,TOP)
    for a,b in zip(fr,fr[1:]): N.strip(a,b,1,TOP)
    for a,b in zip(bk,bk[1:]): N.strip(a[::-1],b[::-1],1,TOP)
    top=fr[-1]+[ah[10]]+bk[-1][::-1]                                  # 腋下一圈 15 点
    prev=top; TP=np.array([N.V[i] for i in top])
    for n_,(z,a,yf,yc,yb,n) in enumerate(SHIRT):
        Q=half_ring(a,yf,yc,yb,z,n,ys=-.009-.002*n_); s=[.55,.28,.08,0,0,0][n_]
        if s: 
            Qx=TP*[a/.116,1,0]; Q[6:9,1]=Q[6:9,1]*(1-s)+Qx[6:9,1]*s
        # 下摆塞进裤腰的堆褶：大而浅，前三道、后三道
        c=np.arange(15); amp=[0,0,.0014,.0036,.0040,.0003][n_]
        wv=np.array([-.2,.5,.9,.1,-.8,.2,1.,-.1,-.8,.5,.9,-.3,-.9,.4,1.]) if n_>=4 else np.array([.1,.9,.6,-.6,-.7,.6,.7,-.6,-.6,.8,.4,-.7,-.6,.7,.6])
        nr=Q[:,:2]-[0,yc]; nr/=np.linalg.norm(nr,axis=1,keepdims=True); Q[:,:2]+=nr*(wv*amp)[:,None]; Q[0,0]=Q[-1,0]=0
        if n_ in(3,4): Q[:,2]+=wv*.0028
        r=N.ring(Q); N.strip(prev,r,1,TOP); prev=r
    waist=prev; REF.update(collar=[c0,c1,c2,c3,c4],yoke=y,ah=ah,fr=fr,bk=bk,rings=RG_ if 0 else [[prev[0]-15*(len(SHIRT)-1-q)+c for c in range(15)] for q in range(len(SHIRT))])
    # 前后片抹平：布面像一张膜，只动前后方向，不留任何横棱
    rg=[top[0]+15*0]; RG=[[prev[0]-15*(len(SHIRT)-1-q)+c for c in range(15)] for q in range(len(SHIRT))]
    for rows,cols,mir in ((fr+[RG[0][:7],RG[1][:7],RG[2][:7]],7,0),(bk+[RG[0][::-1][:7],RG[1][::-1][:7],RG[2][::-1][:7]],7,0)):
        I=np.array(rows); up=(y[:7] if rows[0] is fr[0] else y[::-1][:7]); I=np.r_[[up],I]; Y=np.array([[N.V[v][1] for v in q] for q in I]); Y0=Y.copy()
        if rows[0] is fr[0]:                                   # 前中线：领口往下一条平缓的弧，到腋下以后直垂
            zz=np.array([N.V[q[0]][2] for q in I]); Y[:,0]=interp([(.982,-.1160),(1.005,-.1155),(1.035,-.1148),(1.066,-.1138),(1.093,-.1122),(1.127,-.1088),(1.161,-.1038),(1.177,-.1005),(1.200,-.0955)],zz)[:,0]; Y0=Y.copy()
        Xx=np.array([[N.V[v][0] for v in q] for q in I]); nr=len(I)
        for q,w in((7,.62),(8,.30),(9,.10)):                    # 列距从袖窿到下摆慢慢过渡
            Xx[q,1:6]=Xx[q,1:6]*(1-w)+Xx[6,1:6]/Xx[6,6]*Xx[q,6]*w
            for c in range(1,6): N.V[I[q][c]][0]=Xx[q,c]
        ed=Y[:,6].copy(); ed[7:9]=ed[6]+(ed[9]-ed[6])*np.array([.30,.68]); Y[:,6]=ed      # 腋下到侧缝的边线
        for q in range(1,nr):
            t=np.clip(Xx[q]/Xx[q,6],0,1); K=Y[q,0]+(Y[q,6]-Y[q,0])*((.75*t**2+.25*t**3) if q==1 else (.50*t**2+.50*t**3) if q==2 else (.15*t**2+.85*t**3)); w=[0,1,1,1,1,1,1,1,.7,.3][q]; Y[q,1:6]=(K*w+Y0[q]*(1-w))[1:6]
        for _ in range(9): Y[1:-1,:6]=Y[1:-1,:6]*.5+(Y[:-2,:6]+Y[2:,:6])*.25
        # 腋下放射的一道褶：从腋下角斜向下摆
        sg=-1 if rows[0] is fr[0] else 1
        for q,c_,am in((6,5,.0016),(7,5,.0038),(8,4,.0040),(9,4,.0022),(6,4,-.0010),(7,4,-.0016),(8,3,-.0012),(8,5,-.0018)): Y[q,c_]+=sg*am*1.4
        for a_,b_ in zip(I[1:-1],Y[1:-1]):
            for v,q in zip(a_,b_): N.V[v][1]=q
# ---------- 3 短裤和腿 ----------
if STEP>=3:
    TH=(np.arange(16)-2)*pi/8
    def leg_ring(z,xi,xo,yf,yb,n,yc=None,ni=None):
        t=TH; X,C=sup(t,n)
        if ni: Xi,Ci=sup(t,ni); k=np.sin(t)<-1e-6; X=np.where(k,Xi,X); C=np.where(k,Ci,C)
        cx=(xi+xo)/2; hw=(xo-xi)/2; yc=(yf+yb)/2 if yc is None else yc
        return np.c_[cx+hw*X, np.where(C>0,yc+(yf-yc)*C,yc-(yb-yc)*C), np.full(16,z)]
    prev=waist
    for n_,(z,a,yf,yc,yb,n) in enumerate(BAND+SHORT):
        Q=half_ring(a,yf,yc,yb,z,n,ys=-.021-.0015*n_)
        w,cf,cb,dz=SPLIT.get(z,(0,0,0,0))                    # 越往下越接近两管的前后平面，中缝浅浅收进
        if w:
            K=leg_ring(z,.0040,a,yf+.0008,yb-.0006,3.0,ni=9)[:13]; Q[1:14]=Q[1:14]*(1-w)+K*w
            Q[0,1]=cf; Q[14,1]=cb; Q[[0,14],2]-=dz; Q[[1,13],2]-=dz*.7
            if z<.77: Q[[1,13],0]=.0072; Q[[2,12],0]=.030
        r=N.ring(Q); N.strip(prev,r,2,BOT); prev=r; REF['shorts'].append(r)
    P0=np.array([N.V[i] for i in prev]); zg=.7360
    # 裆：前后中之间一条平的布，两列宽
    m=5; yy=np.linspace(P0[0,1],P0[-1,1],m+0); g=[]; cen=[prev[0]]; side=[prev[1]]
    for j,(yq,z) in enumerate(zip([-.0780,-.033,.0140],[.7520,.7490,.7520])):
        cen.append(N.v((0,yq,z+.001))); side.append(N.v((.0046,yq,z-.002)))
    cen.append(prev[14]); side.append(prev[13])
    for v in cen+side: N.lim[v]=.0025
    for j in range(4): N.face(cen[j],cen[j+1],side[j+1],side[j],2,BOT)
    # 裤管一圈 16：0..12 是外面 13 点，13..15 裆边（后到前）
    lr=prev[1:14]+[side[3],side[2],side[1]]; REF['gusset']=(cen[1:4],side[1:4])
    pr=lr
    for q in SLEG: r=N.ring(leg_ring(*q,ni=9)); N.strip(pr,r,2,BOT,closed=True); pr=r; REF['sleg'].append(r)
    for q in SLEG_IN: r=N.ring(leg_ring(*q,ni=4)); N.strip(pr,r,2,BOT,closed=True); pr=r; REF['sleg'].append(r)
    L=rl.leg_table()
    # 裤口以上接着往上顺延
    def leg_at(z):
        v=[np.interp(z,L[:,0],L[:,c]) for c in range(1,5)]
        if z>L[-1,0]-.004: e=L[-1]-L[-25]; v=[L[-1,c]+e[c]/e[0]*(z-L[-1,0]) for c in range(1,5)]
        return v
    G=lambda z,c,w: np.exp(-((z-c)/w)**2)
    LW=[(.70,.1150,.0655),(.66,.1125,.0660),(.62,.1080,.0675),(.60,.1040,.0680),(.58,.0985,.0675),(.54,.0920,.0650),(.50,.0862,.0622),(.47,.0822,.0600),(.45,.0820,.0585),(.43,.0830,.0575),(.40,.0842,.0572),(.37,.0870,.0580),(.34,.0860,.0590),(.31,.0818,.0600),(.28,.0742,.0607),(.25,.0662,.0613),(.22,.0585,.0617),(.20,.0532,.0620),(.15,.0488,.0625),(.10,.0462,.0630)]
    leg_old=leg_at
    def leg_at(z):
        xi,xo,yf,yb=leg_old(z); w,c=interp(LW,z); k=w/(xo-xi); ym=(yf+yb)/2+.004*np.clip((z-.45)/.2,0,1); kd=1-(1-k)*.95; return [c-w/2,c+w/2,ym+(yf-(yf+yb)/2)*kd,ym+(yb-(yf+yb)/2)*kd]
    LEG=[]
    for z in LEG_Z:
        xi,xo,yf,yb=leg_at(z); calf=G(z,.33,.10); shin=G(z,.27,.16)
        xi+=.0012*G(z,.39,.03)-.0010*G(z,.315,.03)                    # 内侧肌肚低一点，外侧高一点
        yc=(yf+yb)/2+calf*.010-G(z,.55,.10)*.004; Q=leg_ring(z,xi,xo,yf,yb,2.12,yc)
        c=np.array([(xi+xo)/2,yc,z]); a=np.angle(np.exp(1j*TH))
        nr=(Q-c)/np.linalg.norm(Q-c,axis=1,keepdims=True); o=np.zeros(16)
        o-=shin*.0022*(np.exp(-((np.abs(a)-.85)/.35)**2))              # 小腿正面收成圆棱
        A_=np.abs(a)
        o+=.0044*G(z,.466,.021)*np.exp(-(a/.50)**2)                     # 髌骨：一块圆润的
        o-=.0048*G(z,.436,.011)*np.exp(-(a/.42)**2)                     # 下缘转折
        o+=.0012*G(z,.414,.012)*np.exp(-(a/.35)**2)                     # 胫骨结节
        o-=.0046*G(z,.458,.024)*np.exp(-((A_-.98)/.30)**2)              # 两侧微凹
        o+=.0020*G(z,.470,.030)*np.exp(-((A_-2.55)/.24)**2)             # 膝后两条筋，原图 03 的两笔短线
        o-=.0036*G(z,.458,.026)*np.exp(-((A_-pi)/.36)**2)               # 中间腘窝
        o-=.0025*G(z,.15,.05)*np.exp(-((np.abs(a)-2.45)/.35)**2)        # 跟腱两侧
        LEG.append(Q+nr*o[:,None])
    for i,Q in enumerate(LEG):
        r=N.ring(Q); 
        N.strip(pr,r,7 if LEG_Z[i]<.45 else 6,SK,closed=True); pr=r; REF['leg'].append((LEG_Z[i],r))
    legend=pr
# ---------- 4 袖子和手臂 ----------
if STEP>=4:
    PSI=(np.arange(16)-2)*pi/8          # 0 = 朝外上，+ 往后
    def cross(c,d,hu,hv,n=2.0,hvf=None):
        d=np.array(d,float); d/=np.linalg.norm(d); v=np.array([0,1.,0]); v-=d*(v@d); v/=np.linalg.norm(v); u=np.cross(v,d); u*=np.sign(u[0]); S,C=sup(PSI,n)
        return c+np.outer(C*hu,u)+np.outer(S*hv,v)
    cuff=cross(CUFF_C,CUFF_D,.0392,.0432,2.15); A=np.array(ARMHOLE); pr=ah
    dn=CUFF_D/np.linalg.norm(CUFF_D)
    for t,bul,sh in((.16,.0040,.0075),(.42,.0045,.0060),(.72,.0020,.0020)):
        Q=A*(1-t)+cuff*t; up=np.clip(cos(PSI),0,1)
        Q+=np.outer(up**1.5*bul,[.8,0,.6]); Q[:,1]+=np.sin(PSI)*.0025*sin(pi*t); Q+=np.outer(np.clip(-cos(PSI),0,1)**2*sin(pi*t),[-.0030,0,-.0035])
        r=N.ring(Q); N.strip(pr,r,1,TOP,closed=True); pr=r; REF['sleeve'].append(r)
    r=N.ring(A*.045+cuff*.955); N.strip(pr,r,1,TOP,closed=True); pr=r; REF['sleeve'].append(r)
    for a,hu,hv in((0,.0392,.0432),(.0010,.0378,.0418),(-.004,.0364,.0402),(-.026,.0330,.0366)):
        r=N.ring(cross(CUFF_C+dn*a,dn,hu,hv,2.15)); N.strip(pr,r,1,TOP,closed=True); pr=r; REF['sleeve'].append(r)
    t,c,dd,wd=rl.arm_axis(); c=c+[SHX,0]; wd=interp([(0,.0262),(.03,.0260),(.05,.0263),(.065,.0272),(.085,.0278),(.10,.0272),(.12,.0253),(.14,.0232),(.16,.0210),(.18,.0181),(.20,.0163),(.23,.0158)],t)[:,0]; AY=np.array(sorted(ARM_Y)); ARM=[]
    for q in ARM_T:
        if q<0.004: p=c[3]+dd[3]*(q-t[3]); D_=dd[3]; hw=np.interp(q,[-.036,.004],[.0262,.0262])
        elif q>t[-1]: p=c[-1]+dd[-1]*(q-t[-1]); D_=dd[-1]; hw=wd[-1]
        else: p=np.array([np.interp(q,t,c[:,k]) for k in(0,1)]); D_=np.array([np.interp(q,t,dd[:,k]) for k in(0,1)]); hw=np.interp(q,t,wd)
        yc,hv=[np.interp(p[1],AY[:,0],AY[:,k]) for k in(1,2)]; e=.01; dy=(np.interp(p[1]-e,AY[:,0],AY[:,1])-np.interp(p[1]+e,AY[:,0],AY[:,1]))/(2*e)
        Q=cross(np.array([p[0],yc,p[1]]),[D_[0],dy*abs(D_[1]),D_[1]],hw,hv,2.05); G=lambda m,w: np.exp(-((q-m)/w)**2); a=np.angle(np.exp(1j*PSI))
        n=(Q-Q.mean(0)); n/=np.linalg.norm(n,axis=1,keepdims=True); o=np.zeros(16)
        o+=.0042*G(.060,.0125)*np.exp(-((a-1.45)/.36)**2)               # 肘尖（朝后略偏外）
        o-=.0030*G(.061,.017)*(np.exp(-((a-.60)/.3)**2)+np.exp(-((a-2.35)/.3)**2))
        o-=.0026*G(.060,.018)*np.exp(-((a+1.57)/.5)**2)                # 肘窝
        ARM.append(Q+n*o[:,None])
    for i,Q in enumerate(ARM):
        r_prev=pr; r=N.ring(Q); N.strip(pr,r,4 if ARM_T[i]>.062 else 3,SK,closed=True); pr=r; REF['arm'].append((ARM_T[i],r))
J={}; TAG={}
if STEP>=4:                                                  # 肩头和袖山抹圆，肩前不留凹
    SV=set(REF['yoke'][3:14])|set(ah)|set(REF['sleeve'][0])|set(REF['sleeve'][1])|{i for rows in(REF['fr'],REF['bk']) for q in rows[:5] for i in q[3:6]}; nb={i:set() for i in SV}
    for f in N.F:
        for a,b in zip(f,f[1:]+f[:1]):
            if a in nb: nb[a].add(b)
            if b in nb: nb[b].add(a)
    for _ in range(7):
        for lam in(.5,-.47):
            q={i:N.V[i]+lam*(np.mean([N.V[j] for j in nb[i]],0)-N.V[i]) for i in SV}
            for i,p in q.items(): N.V[i]=p
if STEP>=5:
    import hand
    LQ=ARM[-1]; p_=c[-1]; e=np.array([dd[-1][0],0,dd[-1][1]]); O=LQ.mean(0)
    al=np.radians(24.5); D_=np.array([sin(al),-.105,-cos(al)]); D_/=np.linalg.norm(D_); w_=np.array([0,-1.,0]); w_-=D_*(w_@D_); w_/=np.linalg.norm(w_); n_=np.cross(D_,w_); n_*=np.sign(n_[0])
    # 前臂末两圈的朝向逐步转到手的朝向，腕口不留折线
    dA=np.array([dd[-1][0],0,dd[-1][1]]); 
    for ri,wt in((r,.6),(r_prev,.25)):
        C0=np.mean([N.V[i] for i in ri],0); d0=np.cross(N.V[ri[2]]-N.V[ri[10]],N.V[ri[6]]-N.V[ri[14]]); d0/=np.linalg.norm(d0); d0*=np.sign(d0@D_); ax_=np.cross(d0,D_); an=np.arcsin(np.linalg.norm(ax_))*wt; ax_/=np.linalg.norm(ax_)+1e-12
        for i in ri: q=N.V[i]-C0; N.V[i]=C0+q*cos(an)+np.cross(ax_,q)*sin(an)+ax_*(ax_@q)*(1-cos(an))
    F0=len(N.F); J['hand'],TAG['hand']=hand.build(N,pr if False else r,O,(D_,w_,n_),min(STEP,8),FLEX_); J['frame']=(O,D_,w_,n_)
if STEP>=9:
    import foot; TAG['foot']=foot.build(N,legend,STEP)
N.solve(); N.save(OUT)
if STEP>=5:                                                  # 手单独存一份局部坐标（右手，x 朝小指、-y 朝手背、z 朝指尖），平移到 x=1
    O,D_,w_,n_=J['hand' if 0 else 'frame']; keep=[i for i,(f,p) in enumerate(zip(N.F,N.part)) if p==5 or (p==4 and min(np.linalg.norm(N.V[v]-O) for v in f)<.05)]
    F=np.array([N.F[i] for i in keep]); u=np.unique(F); m=np.full(len(N.V),-1); m[u]=np.arange(len(u)); Q=(N.P[u]-O); Q=np.stack([1-Q@w_,-(Q@n_),Q@D_],1)
    sgn=np.linalg.det(np.stack([-w_,-n_,D_])); F=m[F]; F=F if sgn>0 else F[:,::-1]
    np.savez(OUT.replace('.npz','_手.npz'),P=Q,F=F,part=np.full(len(F),5),mat=np.zeros(len(F),int),T=Q)
import pickle; pickle.dump(dict(J=J,TAG=TAG,REF=REF,P=N.P,F=N.F,part=N.part,mat=N.mat,arm=dict(c=[(p[0],0,p[1]) for p in (np.array([np.interp(q,t,c[:,k]) for k in(0,1)]) for q in(.0605,))]) if STEP>=4 else {},map=getattr(N,'map',None),V=np.array(N.V)),open(OUT.replace('.npz','.pkl'),'wb')); print('半边 点',len(N.V),'面',len(N.F),'全身面',2*len(N.F))
