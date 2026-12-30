# 手（精细版）：腕 16 边 → 掌 20 边 → 指根 36 边，手指和拇指都是 12 棱；每道关节掌侧三圈挤密、背侧散开
# 局部坐标：d 往指尖、w 往拇指、n 往手背；尺寸只量自 refs/身体/手.jpg 和 B_四视图
import numpy as np
from geo import sup,plate
rad=np.radians; HS=1.05
#        掌指关节 (d,w,n)        三节长              偏角   滚转 半宽 根/中节/末节   
FING=[((.0625,.0205,.0088),(.0400,.0212,.0228), 4.6, -6,(.0074,.0065,.0057)),
      ((.0672,.0024,.0100),(.0425,.0242,.0245), 0.2,  0,(.0075,.0067,.0059)),
      ((.0640,-.0138,.0084),(.0398,.0225,.0236),-5.0,  6,(.0071,.0064,.0056)),
      ((.0560,-.0270,.0052),(.0312,.0172,.0200),-13.0,14,(.0063,.0055,.0049))]
FLEX=dict(rest=[(12,17,9),(15,20,11),(18,22,12),(20,22,12)],ref=[(7,8,8),(7,9,8),(9,10,8),(11,11,8)],flat=[(0,3,2)]*4)
THUMB=np.array([(.0150,.0165,-.0060),(.0418,.0378,-.0150),(.0672,.0494,-.0180),(.0882,.0552,-.0230)])
NAILDIR=np.array([-.25,.90,.36]); NM=['ix','md','rg','lt']
def nz(v): v=np.array(v,float); return v/np.linalg.norm(v)
def chain(P,T,Nn,Lt,e=.0075):
    S=np.r_[0,np.cumsum([np.linalg.norm(b-a) for a,b in zip(P,P[1:])])]
    def at(s):
        k=int(np.clip(np.searchsorted(S,s,'right')-1,0,len(T)-1)); c=P[k]+T[k]*(s-S[k]); t,n,l=T[k],Nn[k],Lt[k]
        for q in range(1,len(T)):
            u=(s-S[q])/e
            if abs(u)<1: w=(u+1)/2; w=w*w*(3-2*w); t=nz(T[q-1]*(1-w)+T[q]*w); n=nz(Nn[q-1]*(1-w)+Nn[q]*w); l=nz(Lt[q-1]*(1-w)+Lt[q]*w)
        return c,t,n,l
    return P,S,at
def finger(f,fx):
    J,L,sp,roll,_=FING[f]; J=np.array(J)*[HS,1,1]; L=np.array(L)*HS; b=rad(sp); r=rad(roll)
    t0=np.array([np.cos(b),np.sin(b),0]); lat=np.array([np.sin(b),-np.cos(b),0]); n0=np.array([0,0,1.]); n1=n0*np.cos(r)+lat*np.sin(r); l1=lat*np.cos(r)-n0*np.sin(r)
    cum=np.cumsum(rad(np.array(fx,float))); T=[t0*np.cos(a)-n1*np.sin(a) for a in cum]; Nn=[n1*np.cos(a)+t0*np.sin(a) for a in cum]
    P=[J]; 
    for t,l in zip(T,L): P.append(P[-1]+t*l)
    return chain(P,T,Nn,[l1]*3)
def thumb():
    P=[p*[HS,1,1] for p in THUMB]; T=[nz(b-a) for a,b in zip(P,P[1:])]; Nn=[nz(NAILDIR-t*(NAILDIR@t)) for t in T]; L=[np.cross(t,n) for t,n in zip(T,Nn)]; L=[l*np.sign(l[2]) for l in L]
    return chain(P,T,Nn,L,.0065)
A12=np.arange(12)*np.pi/6
def sec(at,s0,k,a,bd,bp,tilt=0,ed=.0062,ep=.0021,ang=A12,pad=0):
    """一圈：角 0 是指背；关节三圈 k=-1,0,1 背侧间距 ed、掌侧间距 ep；pad 指腹中间再鼓一点。返回点和各点的 s"""
    o=[];S=[]
    for x in ang:
        co,si=np.cos(x),np.sin(x); s=s0+k*((ed+ep)/2+(ed-ep)/2*co)-co*tilt; c,t,n,l=at(s); X,C=sup(np.array([x]),2.08); h=bd if co>0 else bp+pad*co*co
        o.append(c+n*C[0]*h+l*X[0]*a); S.append(s)
    return np.array(o),S
def build(N,ring,O,ax,stage=8,flex='rest'):
    ax=np.array([nz(a) for a in ax]); W=lambda p:O+np.asarray(p,float)@ax; tag={}
    def v(p,key,lim=.0018): i=N.v(W(p)); N.lim[i]=lim; tag[i]=key; return i
    tune=stage>=8; fx=FLEX[flex if tune else 'flat']; FR=[finger(f,fx[f]) for f in range(4)]; TH=thumb()
    J={NM[f]:[W(p) for p in FR[f][0]] for f in range(4)}; J['th']=[W(p) for p in TH[0]]
    J['n']={**{NM[f]:[ (FR[f][2](s)[2])@ax for s in (FR[f][1][:3]+1e-4)] for f in range(4)},'th':[(TH[2](s)[2])@ax for s in TH[1][:3]+1e-4]}
    J['l']={**{NM[f]:[ (FR[f][2](s)[3])@ax for s in (FR[f][1][:3]+1e-4)] for f in range(4)},'th':[(TH[2](s)[3])@ax for s in TH[1][:3]+1e-4]}
    def cap(r,rev=False):                                      # 12 边封口：五片
        for q in((1,0,11,2),(2,11,10,3),(3,10,9,4),(4,9,8,5),(5,8,7,6)): N.face(*(q_ if 0 else r[q_] for q_ in q),5,0)
    def nail(at,s0,s1,prof,key):                               # prof: [(s,半宽,背厚)]，甲面跟着指背截面走
        G=[];M_=[]; X=np.radians([-43,-15,15,43]); Q=np.array(prof)
        for u in(0,.36,.72,1.):
            row=[];nn=[]
            for x in X:
                m=np.cos(x*1.75); s=s0+(s1-s0)*u+(-.0017*m if u==0 else .0014*m if u==1 else 0); c,t,n,l=at(s); aa,hh=[np.interp(s,Q[:,0],Q[:,k]) for k in(1,2)]; A_,C_=sup(np.array([x]),2.08)
                nn.append(nz(n*np.cos(x)*aa+l*np.sin(x)*hh)); row.append(c+n*C_[0]*hh+l*A_[0]*aa*(1-.10*u*u)+nn[-1]*(.00024+.00020*(abs(x)<.4)))
            G.append(row); M_.append(nn)
        plate(N,lambda p:v(p,(key,s0),.0006),[[p for p in q_] for q_ in G],M_,5)
    # ---------- 指根 36 点 ----------
    DE=np.radians([-60,-30,0,30,60]); sD=[.0102,.0126,.0134,.0126,.0102]; sP=[.0150,.0164,.0168,.0164,.0150]
    def q(f,s,ang,kb=1.):
        c,t,n,l=FR[f][2](s*HS); a=FING[f][4][0]; return c+n*np.cos(ang)*a*kb+l*np.sin(ang)*a
    RD,RP,RS=[None]*17,[None]*17,{}
    for f in range(4):
        for k in(1,2,3): RD[4*f+k]=(q(f,sD[k],DE[k],1.03),[(f,sD[k],1)]); RP[4*f+k]=(q(f,sP[k],np.pi-DE[k],1.12),[(f,sP[k],1)])
    for e in range(5):
        fs=[(e-1,1)]*(e>0)+[(e,-1)]*(e<4); w=1/len(fs); ed=len(fs)==1
        mm=lambda s,x:np.mean([q(f,s,sg*x) for f,sg in fs],0)
        RD[4*e]=(mm(.0102 if ed else .0116,rad(58))-np.array([0,0,0 if ed else .0002]),[(f,.0102,w) for f,_ in fs])
        RS[4*e]=(mm(.0128 if ed else .0172,rad(90)),[(f,.0150,w) for f,_ in fs]); RP[4*e]=(mm(.0150 if ed else .0168,rad(124)),[(f,.0150,w) for f,_ in fs])
    rD=[v(p,('m',t)) for p,t in RD]; rP=[v(p,('m',t)) for p,t in RP]; rS={i:v(p,('m',t)) for i,(p,t) in RS.items()}
    for i in [rD[4*e] for e in(1,2,3)]+[rS[4*e] for e in(1,2,3)]: N.lim[i]=.0005
    # ---------- 四指 ----------
    AF=np.radians([-60,-30,0,30,60,90,120,150,180,210,240,270])
    for f in range(4):
        P,S,at=FR[f]; a0,a1,a2=FING[f][4]; tot=S[3]; z=1 if tune else 0
        ST=[(S[1]*.50,0,a0*.97,a0*.90,a0*.98,.0004),(S[1]*.70,0,a0*.915,a0*.85,a0*.95,.0004),
            (S[1],-1,a1*1.03,a1*.97,a1*.95,0),(S[1],0,a1*1.075,a1*1.0,a1*.90,0),(S[1],1,a1*1.03,a1*.95,a1*.95,0),(S[1]+(S[2]-S[1])*.53,0,a1*.95,a1*.86,a1*.97,.0004),
            (S[2],-1,a2*1.02,a2*.92,a2*.96,0),(S[2],0,a2*1.055,a2*.93,a2*.90,0),(S[2],1,a2*1.02,a2*.88,a2*.98,0),
            (S[2]+.0108*HS,0,a2*1.0,a2*.82,a2*1.06,.0004),(tot-.0058,0,a2*.87,a2*.70,a2*.92,.0003),(tot-.0018,0,a2*.52,a2*.36,a2*.52,0)]
        prev=rD[4*f:4*f+5]+[rS[4*f+4]]+rP[4*f:4*f+5][::-1]+[rS[4*f]]
        for m,(s,k,a,bd,bp,pd) in enumerate(ST):
            if not tune: a=bd=bp=(a0,a1,a2)[0 if m<2 else 1 if m<6 else 2]*(1 if m<10 else .8 if m==10 else .5)
            Q,Sv=sec(at,s,k,a,bd,bp,0,.0060 if s==S[1] else .0048,.0020,AF,pd*z); kk=k if s in(S[1],S[2]) else None; r=[v(p,('f',f,s_,(1 if s==S[1] else 2,kk) if kk is not None else (0 if s<S[1] else 1 if s<S[2] else 2,None)),.0018 if m<11 else .0005) for p,s_ in zip(Q,Sv)]
            if stage>=7 or m: N.strip(prev,r,5,0,closed=True)
            prev=r
        cap(prev)
        if stage>=8: nail(at,S[2]+.0072*HS,tot-.0034,[(s,a,bd) for s,k,a,bd,bp,pd in ST[8:]],('f',f))
    # ---------- 拇指 ----------
    P,S,at=TH; tot=S[3]; L0,L1,L2=np.diff(S)
    ST=[(L0*.70,0,.0152,.0132,.0135,.0118,0),(S[1]-.0050,0,.0126,.0113,.0120,.0072,0),(S[1]+.0014,0,.0104,.0098,.0103,.0034,0),(S[1]+.0082,0,.0087,.0084,.0091,.0008,.0003),(S[1]+L1*.60,0,.0076,.0073,.0081,0,.0004),
        (S[2],-1,.0072,.0070,.0071,0,0),(S[2],0,.0075,.0071,.0068,0,0),(S[2],1,.0073,.0066,.0072,0,0),(S[2]+.0112,0,.0072,.0059,.0077,0,.0004),(tot-.0062,0,.0062,.0048,.0066,0,.0003),(tot-.0018,0,.0040,.0027,.0040,0,0)]
    tr=[]; pr=None
    for m,(s,k,a,bd,bp,tl,pd) in enumerate(ST):
        if not tune: bd=bp=a
        Q,Sv=sec(at,s,k,a,bd,bp,tl,.0052,.0022,A12,pd); r=[v(p,('t',0,s_,m),.0018 if m<10 else .0005) for p,s_ in zip(Q,Sv)]; tr.append(r)
        if pr is not None and (stage>=6 or m>3): N.strip(pr,r,5,0,closed=True)
        pr=r
    r=pr
    for q4 in((1,0,11,2),(2,11,10,3),(3,10,9,4),(4,9,8,5),(5,8,7,6)): N.face(*[r[i] for i in q4],5,0)
    if stage>=8: nail(at,S[2]+.0074,tot-.0036,[(s,a,bd) for s,k,a,bd,bp,tl,pd in ST[7:]],('t',0))
    if stage<6: return J,tag
    # ---------- 掌 ----------
    PS=(np.arange(16)-2)*np.pi/8; M=[np.array(FING[f][0])*[HS,1,1] for f in range(4)]; dM=np.array([m[0] for m in M]); CI=[0,1,3,5,7,8]
    def ring16(d,wr,wu,nd,npv,n):
        X,C=sup(PS,n); return np.stack([np.full(16,d*HS),np.where(X>0,-X*wu,-X*wr),np.where(C>0,C*nd,C*npv)],1)
    h0=ring16(.0065,.0193,.0191,.0160,.0160,2.08); h1=ring16(.0140,.0228,.0222,.0177,.0200,2.12); h2=ring16(.0215,.0255,.0246,.0183,.0220,2.2)
    if tune:
        h0[13:15,1]+=.0010; h0[7:9,2]-=.0004
        h1[7:9,2]-=[.0010,.0024]; h1[9,2]+=.0008; h1[10,2]+=.0022; h1[11,2]-=.0006; h1[15,1]+=.0012; h1[14]=(.0135*HS,.0274,-.0014); h1[13]=(.0135*HS,.0282,-.0130); h1[12]=(.0130*HS,.0186,-.0232)
        h2[7:9,2]-=[.0012,.0018]; h2[9,2]+=.0008; h2[10,2]+=.0040; h2[11]=(.0205*HS,.0100,-.0238); h2[15,1]+=.0028; h2[14]=(.0215*HS,.0336,-.0004); h2[13]=(.0215*HS,.0345,-.0140); h2[12]=(.0215*HS,.0200,-.0268)
    def row(dd,edge,nd,nps,wk):
        w=np.interp(np.arange(9),CI,[edge[0]]+[m[1]*wk for m in M]+[edge[1]]); w[[2,4,6]]=[(M[i][1]+M[i+1][1])/2*wk for i in range(3)]
        d=np.interp(np.arange(9),CI,[dd[0]-.001,*dd,dd[3]-.002]); return np.stack([d,w,nd],1),np.stack([d,w,nps],1)
    bs=np.interp(np.arange(9),CI,[.0165,.0177,.0190,.0170,.0128,.0108]); z=1. if tune else 0.
    ps=lambda *t:np.array(t)
    DC,PC=row(np.array([.0300,.0305,.0300,.0290])*HS,(.0262,-.0258),bs*.985+ps(-.0010,0,0,0,.0002,.0004,.0004,.0014,.0008),ps(-.0120,-.0276,-.0252,-.0180,-.0168,-.0190,-.0212,-.0220,-.0166),.90)
    DD,PD=row(np.array([.0400,.0412,.0402,.0370])*HS,(.0274,-.0280),bs*.99+ps(.0002,0,.0002,.0002,.0002,.0002,.0002,.0008,.0006),ps(-.0100,-.0264,-.0206,-.0150,-.0142,-.0162,-.0184,-.0196,-.0148),.93)
    DE_,PE=row(dM-[.0150,.0160,.0152,.0135],(.0284,-.0304),bs+ps(.0008,.0002,-.0002,.0002,-.0003,.0002,-.0003,.0002,.0006)*z,ps(-.0070,-.0160,-.0124,-.0114,-.0112,-.0118,-.0136,-.0160,-.0100),.965)
    SC=((.0300*HS,.0330,-.0002),(.0285*HS,-.0276,-.0012)); SD=((.0395*HS,.0334,.0016),(.0360*HS,-.0303,-.0010)); SE=((dM[0]-.0150,.0322,.0040),(dM[3]-.0155,-.0326,-.0002))
    PE[0]=(dM[0]-.0140,.0308,-.0058); PE[1]=(dM[0]-.0150,.0205,-.0166); PC[1,1]=.0192; PD[1,1]=.0200
    def r16(Q,k): return [v(p,('p',p[0]),.0025) for p in Q]
    H0,H1,H2=r16(h0,0),r16(h1,1),r16(h2,2)
    def r20(D,P,S_,hole): return [v(p,('p',p[0]),.0022) for p in D]+[v(S_[1],('p',S_[1][0]),.0022)]+[None if hole and i==0 else v(P[i],('p',P[i][0]),.0022) for i in range(8,-1,-1)]+[v(S_[0],('p',S_[0][0]),.0022)]
    RC,RDd,RE=r20(DC,PC,SC,True),r20(DD,PD,SD,True),r20(DE_,PE,SE,False)
    # 掌指关节两圈 36 点：F 在关节近侧，G 在关节上
    Wc=np.zeros(17); Bn=np.zeros(17); Pn=np.zeros(17); Dd=np.zeros(17); web=[.0293]+[(M[i][1]+M[i+1][1])/2 for i in range(3)]+[-.0330]
    for f in range(4):
        for k,u in enumerate((0,.52,1,.52,0)):
            i=4*f+k; e=web[f] if k<2 else web[f+1]; Wc[i]=M[f][1]*u+e*(1-u)
    xw=-Wc; xM=[-.0293]+[-m[1] for m in M]+[.0330]; Bn=np.interp(xw,xM,[.0140,.0181,.0193,.0174,.0133,.0092]); Pn=np.interp(xw,xM,[-.0056,-.0140,-.0134,-.0134,-.0140,-.0088]); Dd=np.interp(xw,xM,[dM[0]-.001,*dM,dM[3]-.002])
    ph=np.abs((np.arange(17)%4)-2)/2                            # 0 指中线，1 指缝
    kn=z*(.0006*(1-ph)**1.5-.0004*ph**2); kn[[0,16]]=0
    Fd=np.stack([Dd-.0045,Wc,Bn+kn*.7],1); Fp=np.stack([Dd-.0035,Wc,Pn+.0005*ph*z],1)
    Rd=np.array([p for p,_ in RD]); Rp_=np.array([p for p,_ in RP]); Gd=Fd*.45+Rd*.55; Gp=Fp*.45+Rp_*.55; Gd[:,2]+=.0008*(1-ph)*z+.0008*ph*z+.0004; Gp[:,2]-=(.0008*(1-ph)+.0002*ph)*z
    def tg(i,s): 
        t=RD[i][1]; return ('m',[(f,s,w) for f,_,w in t])
    s0F,s8F=np.array([dM[0]-.0045,.0318,.0052]),np.array([dM[3]-.0065,-.0345,.0008]); s0R,s8R=RS[0][0],RS[16][0]; s0G,s8G=s0F*.45+s0R*.55,s8F*.45+s8R*.55
    mk=lambda D,Pp,a,b,s:[v(D[i],tg(i,s)) for i in range(17)]+[v(b,('m',[(3,s,1)]))]+[v(Pp[i],tg(i,s)) for i in range(16,-1,-1)]+[v(a,('m',[(0,s,1)]))]
    RF=mk(Fd,Fp,s0F,s8F,-.0040); RG=mk(Gd,Gp,s0G,s8G,.0052); RR=rD+[rS[16]]+rP[::-1]+[rS[0]]
    N.strip(ring,H0,5,0,closed=True); N.strip(H0,H1,5,0,closed=True)
    rot=lambda R:[R[i] for i in(15,0,1,2,3,4,5,6,7,8,9,10,11,12,13,14)]
    A1,A2=rot(H1),rot(H2); HOLE=(13,14)
    for i in range(16):
        if i not in HOLE: j=(i+1)%16; N.face(A1[i],A2[i],A2[j],A1[j],5,0)
    toB=[0,1,2,3,6,7,8,9,10,11,12,15,16,17,18,19]
    for i in range(16):                                        # 16 → 20：手背、掌心各一处 1 变 3
        j=(i+1)%16; a,b=A2[i],A2[j]; bi,bj=toB[i],toB[j]
        if i in HOLE: continue
        if (bj-bi)%20==1: N.face(a,RC[bi],RC[bj],b,5,0); continue
        B=[RC[bi+k] for k in range(4)]; V=N.V; i1=v([0,0,0],('p',.024)); i2=v([0,0,0],('p',.024)); V[i1]=V[a]*.30+V[b]*.12+V[B[1]]*.46+V[B[0]]*.12; V[i2]=V[b]*.30+V[a]*.12+V[B[2]]*.46+V[B[3]]*.12
        for q4 in((a,i1,i2,b),(a,B[0],B[1],i1),(i1,B[1],B[2],i2),(i2,B[2],B[3],b)): N.face(*q4,5,0)
    for X,Y in((RC,RDd),(RDd,RE)):
        for i in range(20):
            if i not in(17,18): j=(i+1)%20; N.face(X[i],Y[i],Y[j],X[j],5,0)
    for e,f0 in [(2*f,4*f) for f in range(4)]+[(10+2*f,18+4*f) for f in range(4)]:      # 每根手指 2 变 4
        a,b,c=RE[e],RE[e+1],RE[e+2]; p=RF[f0:f0+5]; V=N.V; i1,i2,i3=[v([0,0,0],('p',.055)) for _ in range(3)]
        V[i2]=V[b]*.45+V[p[2]]*.55; V[i1]=(V[a]+V[b])*.20+V[p[1]]*.6; V[i3]=(V[c]+V[b])*.20+V[p[3]]*.6
        for x,pi in((i1,p[1]),(i2,p[2]),(i3,p[3])): tag[x]=('m',[(f,-.0085,w) for f,_,w in tag[pi][1]])
        for q4 in((a,p[0],p[1],i1),(i1,p[1],p[2],i2),(i2,p[2],p[3],i3),(i3,p[3],p[4],c),(a,i1,i2,b),(b,i2,i3,c)): N.face(*q4,5,0)
    for (a,b),(c,d) in(((8,9),(16,17)),((9,10),(17,18)),((18,19),(34,35)),((19,0),(35,0))): N.face(RE[a],RF[c],RF[d],RE[b],5,0)
    N.strip(RF,RG,5,0,closed=True)
    if stage>=7: N.strip(RG,RR,5,0,closed=True)
    tag['掌']=dict(A1=A1,A2=A2,RC=RC,RD=RDd,RE=RE,H0=H0,RF=RF,RG=RG,RR=RR)
    hole=[A1[14],A1[15],A2[15],RC[19],RDd[19],RE[19],RE[18],RE[17],RDd[17],RC[17],A2[13],A1[13]]
    N.strip(hole,tr[0],5,0,closed=True)
    if tune:                                                   # 掌面抹柔（Taubin，不缩小），手指不动
        mv={i for i,k in tag.items() if i!='掌' and (k[0]=='p' or (k[0]=='m' and (k[1][0][1]<.009 or len(k[1])>1)))}|set(tr[0])|set(tr[1])|set(tr[2]); nb={i:set() for i in mv}
        for f in N.F:
            for a,b in zip(f,f[1:]+f[:1]):
                if a in nb: nb[a].add(b)
                if b in nb: nb[b].add(a)
        ids=[i for i in mv if nb[i]]
        for it in range(8):
            for lam in(.45,-.46):
                new={i:N.V[i]+lam*(np.mean([N.V[j] for j in nb[i]],0)-N.V[i]) for i in ids}
                for i,p in new.items(): N.V[i]=p
        wb={i for i in tag if i!='掌' and tag[i][0]=='m' and len(tag[i][1])>1}; wb|={i for i in list(wb) for i in nb.get(i,())}; nw={i:set() for i in wb}
        for f in N.F:
            for a,b in zip(f,f[1:]+f[:1]):
                if a in nw: nw[a].add(b)
                if b in nw: nw[b].add(a)
        for it in range(5):                                    # 指缝的蹼单独抹顺
            for lam in(.5,-.30):
                new={i:N.V[i]+lam*(np.mean([N.V[j] for j in nw[i]],0)-N.V[i]) for i in wb}
                for i,p in new.items(): N.V[i]=p
        for e in(4,8,12):                                      # 手背一侧的沟从指根到掌逐渐变浅，不留尖折
            N.V[rD[e]]=N.V[rD[e]]+ax[2]*.0007; N.V[RG[e]]=N.V[RG[e]]-ax[2]*.0004; N.V[RF[e]]=N.V[RF[e]]-ax[2]*.0001
            for R_ in(rD,RG,RF):
                for k in(-1,0,1): N.lim[R_[e+k]]=.0004
        W2=[rD[e+k] for e in(4,8,12) for k in(-1,0,1)]+[rS[e] for e in(4,8,12)]+[rP[e+k] for e in(4,8,12) for k in(-1,0,1)]+[RG[e+k] for e in(4,8,12) for k in(-1,0,1)]; W2=set(W2); nq={i:set() for i in W2}
        for f in N.F:
            for a,b in zip(f,f[1:]+f[:1]):
                if a in nq: nq[a].add(b)
                if b in nq: nq[b].add(a)
        for it in range(3):                                    # 蹼面再放宽一点，和两边手指连成弧面
            new={i:N.V[i]+.45*(np.mean([N.V[j] for j in nq[i]],0)-N.V[i]) for i in W2}
            for i,p in new.items(): N.V[i]=p; N.lim[i]=.0005
        for R_,lo,hi,ps_,sh in((RE,10,19,1,0),(RF,18,35,4,0),(RG,18,35,4,-.0016),(RR,18,35,1,-.0008),(RF,0,17,3,0),(RG,0,17,2,0)):      # 四指根的软垫连成横向一排，不留竖棱
            I_=R_[lo:hi]; dk=lo==0; q=np.array([(N.V[i]-O)@ax[2] for i in I_]); q0=q.copy()
            for _ in range(ps_): q[1:-1]=.25*q[:-2]+.5*q[1:-1]+.25*q[2:]
            q[1:-1]+=sh
            for i,a_,b_ in zip(I_,q0,q): N.V[i]=N.V[i]+ax[2]*(b_-a_)*(.7 if dk else 1); N.lim[i]=.0007
        for it in range(7):                                    # 拇指根一圈多抹几下，虎口不留棱
            new={i:N.V[i]+.4*(np.mean([N.V[j] for j in nb[i]],0)-N.V[i]) for i in set(hole)|set(tr[0])|set(tr[1]) if i in nb}
            for i,p in new.items(): N.V[i]=p
    return J,tag
