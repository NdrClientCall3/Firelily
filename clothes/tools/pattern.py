# 上衣裁片（纯 numpy）。教程 A1-A4：前片、后片、袖片都是平的四边格，只有缝合边把它们连起来
import numpy as np
# ---- 裁片尺寸：全部由 fit.py 按素体截面算，这里只写松量和款式 ----
import fit,os
STYLE=os.environ.get('CL_STYLE','sailor')
N_=not fit.OLD
if STYLE=='tee': fit.REF.update(arm_w=.101,hem_w=.106,hem_z=.930,ease_y=.007)
STY=dict(NECK=.058, NKB=.008, V_Z=1.154, NK_X=.052, EASE=.985,              # 平片领口半宽、V 尖高度、颈侧点、横向松量
 BL=-.007, BLB=.003, BC=.020, FW=.018, RP=.006, FREE=-1., HI=.005, HB=-.006, FS=.010,                                     # 衣长多留的堆量、后中再多留的垂量、前下摆中间多留的宽
 SL=.186, SLA=72, SLW=.144, GAP=.03, YF=-.185, YB=.105,            # 袖长（上缘）、袖子和竖直的夹角、袖口半围
 NN=14, NS=14, NA=28, ND=22, NL=22)                               # 领口、肩、袖窿、侧缝、袖长 的格数
if N_ and STYLE!='tee': fit.REF['ease_y']=.005
if N_: STY.update(BLB=-.012 if fit.DZ else -.006,BC=.004,HI=.001)      # 后背不多留垂量，下摆不鼓
if STYLE=='tee': STY.update(V_Z=1.214,NK_X=.056,NECK=.060,NKB=.002,BL=-.004,BLB=-.004,BC=.0,FW=.002,RP=.0,HI=.0,FS=.004,SL=.128,SLA=72,SLW=.112,NA=26,ND=26,NL=16)
if STYLE=='tee' and N_: STY.update(V_Z=1.192,NK_X=.067,NECK=.071,BL=.0,BLB=.0,SL=.166,SLW=.142,WST=.013,UND=.022,SX=.010); fit.REF.update(arm_w=.111,hem_w=.121,hem_z=.900,ease_y=.010)      # 圆领、肩线到肩头、袖到上臂中段
STY['V_Z']+=fit.DZ
def quarter(a,b,n=300,e=.75):
    t=np.linspace(0,np.pi/2,n); return np.stack([a*np.sin(t)**e,b*np.cos(t)**e],1)
def plen(p): return np.linalg.norm(np.diff(p,axis=0),axis=1).sum()
def auto(**kw):
    p=dict(STY); p.update({k:v for k,v in kw.items() if k in STY}); d=fit.shirt(); z0=p['HEM']=d['HEM']; yc=p['YC']=fit.YC
    a,f,b=d['ring_hem']; p['RH']=(a,yc-f,b-yc); a2,f2,b2=d['ring_arm']; p['RA']=(a2,yc-f2,b2-yc)
    A,D=d['SH'],fit.AD; p['A0'],p['AD']=np.array((A[0],-.010 if fit.OLD else A[1],A[2])),np.array((D[0],0,D[2]))/np.hypot(D[0],D[2])
    if fit.OLD: p['SLA']-=1.15*(np.degrees(np.arctan2(p['AD'][0],-p['AD'][2]))-21.6)      # 手臂本来就抬得高的身体，袖子少斜一点
    p['APZ']=min(1.112+fit.DZ,A[2]-(a2+.047-A[0])*(-D[2]/D[0])); p['SIDE']=p['APZ']-z0-.003
    for k,h,ah in(('F',p['RH'][1],p['RA'][1]),('B',p['RH'][2],p['RA'][2])): p['WH'+k]=plen(quarter(a,h))*p['EASE']; p['WA'+k]=plen(quarter(a2,ah))*p['EASE']*(.97 if k=='F' else .93)
    x=p['NK_X']; p['NKZ_']=fit.top(x)+.008; p['TIP']=d['XT']+.002; e=lambda fr:max(fit.path(.05,fr,z0),fit.path(.06,fr,z0))+.004; g=lambda fr:min(fit.path(.10,fr,z0),fit.path(.09,fr,z0))-.010
    p['F_NECK'],p['B_NECK'],p['F_TIP'],p['B_TIP']=e(1),e(0)-.004,g(1),g(0); p['F_V']=p['V_Z']-z0+.003; p['BKZ']=min(1.267+fit.DZ,p['NKZ_']-.012); p['BKY']=fit.back(p['BKZ'])+.009; p['B_MID']=p['BKZ']-z0+.004
    for k in('F_NECK','F_TIP','F_V'): p[k]+=p['BL']
    for k in('B_NECK','B_TIP','B_MID'): p[k]+=p['BLB']
    p['SIDE']+=.003+p.get('SX',0); p['WHF']+=p['FW']/2; p['WAF']+=p['FW']*.3
    p['NKZ']=fit.top(x)+(.005 if STYLE=='tee' and N_ else .008); p['TZ']=fit.top(d['XT'])+.009
    if not fit.OLD and 'SL' not in kw:                                  # 袖长、袖斜按这具身体的肩点到袖口实长定：上缘不多不少，袖底多留 16 毫米出腋下那道褶
        kL,kR=p['SL']/.186,p['SLW']/.148; d2=np.array((p['AD'][0],p['AD'][2])); n2=np.array((-d2[1],d2[0])); a0=p['A0'][[0,2]]; f_=lambda l,r:a0+d2*l*(kL*1.12-.12)+n2*r*kR
        top3=f_(.132,.056); und=f_(.158,-.040); S3=np.array((p['TIP']-.003,p['TZ'])); A3=np.array((p['RA'][0]-.005,p['APZ'])); p['SL']=np.linalg.norm(top3-S3)*1.03+.003; du=np.linalg.norm(und-A3)+p.get('UND',.016)
        S2=np.array((p['TIP'],p['F_TIP'])); A2=np.array((p['WAF'],p['SIDE']+p['FS'])); best=[]
        for sa in np.arange(35,95,1.):
            a_=np.radians(sa); o_=S2+np.array((np.sin(a_),-np.cos(a_)))*p['SL']+np.array((-np.cos(a_),-np.sin(a_)))*p['SLW']; best.append((abs(np.linalg.norm(o_-A2)-du)+(1 if o_[0]<A2[0]-.01 else 0),sa))
        p['SLA']=min(best)[1]; p['SL_auto']=1
    for k,v in kw.items():
        if k not in STY and k in p: p[k]=p[k]+v              # 在自动值上加减，微调用
    return p
PRM=auto()
def lerp(a,b,n): t=np.linspace(0,1,n+1)[:,None]; return np.asarray(a)*(1-t)+np.asarray(b)*t
def bez(a,c,b,n):
    t=np.linspace(0,1,400)[:,None]; q=np.asarray(a)*(1-t)**2+2*np.asarray(c)*t*(1-t)+np.asarray(b)*t*t; return resample(q,n)
def resample(q,n):
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; u=np.linspace(0,s[-1],n+1); return np.stack([np.interp(u,s,q[:,k]) for k in range(q.shape[1])],1)
def coons(L,R,B,T):
    """L、R 沿行（m+1 点），B、T 沿列（n+1 点）"""
    m,n=len(L)-1,len(B)-1; u=np.linspace(0,1,n+1)[None,:,None]; v=np.linspace(0,1,m+1)[:,None,None]
    return L[:,None]*(1-u)+R[:,None]*u+B[None]*(1-v)+T[None]*v-(B[0]*(1-u)*(1-v)+B[-1]*u*(1-v)+T[0]*(1-u)*v+T[-1]*u*v)
def relax(G,k=200):
    for _ in range(k): G[1:-1,1:-1]=.25*(G[2:,1:-1]+G[:-2,1:-1]+G[1:-1,2:]+G[1:-1,:-2])
    return G
def panel(p,front):
    z=p['HEM']; sx=0 if front else p['NKB']; neck=(p['NECK']+sx,z+(p['F_NECK'] if front else p['B_NECK'])); tip=(p['TIP']+sx,z+(p['F_TIP'] if front else p['B_TIP']))
    mid=(0,z+(p['F_V'] if front else p['B_MID'])); K='F' if front else 'B'; arm=(p['WA'+K],z+p['SIDE']+(p['FS'] if front else 0)); hem=(p['WH'+K],z)
    nk=bez(mid,(.030,mid[1]+(neck[1]-mid[1])*.46),neck,p['NN']) if front and STYLE!='tee' else bez(mid,(neck[0]*.85,mid[1]-.001),neck,p['NN'])
    T=np.r_[nk,lerp(neck,tip,p['NS'])[1:]]
    ah=bez(arm,(tip[0]-(.006 if front else .015),arm[1]+.045),tip,p['NA'])                # 袖窿：腋下往里弯一点再上到肩点
    sd=lerp(hem,arm,p['ND']); sd[:,0]-=p.get('WST',0)*np.exp(-((sd[:,1]-.985)/.035)**2)               # 腰侧收一点，显出身体的弧
    Rr=np.r_[sd,ah[1:]]
    dz=0 if front else p['BC']; B=lerp((0,z),hem,p['NN']+p['NS']); B[:,1]-=dz*np.cos(np.clip(B[:,0]/hem[0]/.85,0,1)*np.pi/2)**2; L=lerp(B[0],mid,p['ND']+p['NA'])
    return relax(coons(L,Rr,B,T),60),ah
def sleeve(p,ah,front):
    """袖片：一边和袖窿点数一样，斜摆在上臂外侧"""
    a=np.radians(p['SLA']); d=np.array((np.sin(a),-np.cos(a))); q=np.array((-np.cos(a),-np.sin(a))); cap=ah+np.array((p['GAP'],0))
    o=cap[-1]+d*p['SL']; I0=o+q*p['SLW']; I0=I0+(cap[0]-I0)*.10; se=(I0-cap[0])/np.linalg.norm(I0-cap[0]); pe=np.array((se[1],-se[0])); pe=pe if pe@(o-I0)>0 else -pe
    L_=np.linalg.norm(o-I0); t=np.linspace(0,1,300)[:,None]; c1,c2=I0+pe*L_*.16,o+q*L_*.36
    cuff=resample(I0*(1-t)**3+3*c1*t*(1-t)**2+3*c2*t*t*(1-t)+o*t**3,p['NA'])                # 袖口两端都和缝垂直，缝起来是一圈圆的，不出尖角
    return relax(coons(cap,cuff,lerp(cap[0],cuff[0],p['NL']),lerp(cap[-1],cuff[-1],p['NL'])),60)     # [袖窿行, 袖长列]
def build(p,parts=('F','B','S')):
    V=[];F=[];E=[];ID={}; sew=[]
    def add(G,y,sx,name,flip):
        n=sum(map(len,V)); m,k=G.shape[:2]; I=n+np.arange(m*k).reshape(m,k); ID[name]=I
        V.append(np.c_[G[...,0].ravel()*sx,np.full(m*k,y),G[...,1].ravel()])
        q=np.stack([I[:-1,:-1],I[:-1,1:],I[1:,1:],I[1:,:-1]],-1).reshape(-1,4); F.append(q[:,::-1] if flip else q); return I
    Gf,af=panel(p,True); Gb,ab=panel(p,False)
    def both(G,y,name,flip):                      # 左右镜像，中线共用
        g=np.concatenate([G[:,:0:-1]*(-1,1),G],1); return add(g,y,1,name,flip)
    if 'F' in parts: A=both(Gf,p['YF'],'F',False)
    if 'B' in parts: Bk=both(Gb,p['YB'],'B',True)
    if 'S' in parts:
        for s,sx in(('L',1),('R',-1)):
            add(sleeve(p,af,True),p['YF']+.06,sx,'SF'+s,sx<0); add(sleeve(p,ab,False),p['YB']-.02,sx,'SB'+s,sx>0)
        nd,nn=p['ND'],p['NN']
        sew=[(A[:nd+1,0],Bk[:nd+1,0]),(A[:nd+1,-1],Bk[:nd+1,-1]),(A[-1,:p['NS']+1],Bk[-1,:p['NS']+1]),(A[-1,-p['NS']-1:],Bk[-1,-p['NS']-1:])]
        for s,c in(('L',-1),('R',0)):
            for k,K in(('SF',A),('SB',Bk)): sew.append((K[nd:,c],ID[k+s][:,0]))
            sew+=[(ID['SF'+s][-1],ID['SB'+s][-1]),(ID['SF'+s][0],ID['SB'+s][0])]     # 袖中缝、袖底缝
    sew=np.concatenate([np.stack(x,1) for x in sew]) if sew else np.zeros((0,2),int)
    return np.concatenate(V),np.concatenate(F),sew,ID
def neckline(p,surf,n,front):
    """领口线钉在身上的位置：正面看是一条略向外弓的线，前后贴身体外 9 毫米。surf(x,z)->前表面 y"""
    NK=np.array([(0,surf(0,p['V_Z'])-.0085,p['V_Z']),(p['NK_X'],fit.YS,p['NKZ']),(0,p['BKY'],p['BKZ'])])      # 钉点：V 尖、颈侧、后领中
    if front:
        q=resample(bez(NK[0],((.021,-.110 if fit.OLD else surf(.021,1.20+fit.DZ)-.010,1.226+fit.DZ) if STYLE!='tee' else (p['NK_X']*.92,fit.YS-.071,p['V_Z']+.004)),NK[1],60),n)
        for k in range(1,n):
            y=surf(q[k,0],q[k,2]); 
            if y is not None: q[k,1]=min(q[k,1],y-.008)
        for _ in range(3): q[1:-1,1]=.25*q[:-2,1]+.5*q[1:-1,1]+.25*q[2:,1]
        return q
    a=np.linspace(0,np.pi/2,n+1); return np.stack([NK[1,0]*np.sin(a)**.95,NK[2,1]+(NK[1,1]-NK[2,1])*(1-np.cos(a)),NK[2,2]+(NK[1,2]-NK[2,2])*(1-np.cos(a))**1.0],1)
def tee_folds(p):
    """白短袖松褶的走向（正面、背面）：只留几道大的：正面左右腰侧各一道、一侧腋下一道浅的，后腰一道弧。布料起头和画影子共用"""
    z1,zw,ax=p['APZ'],fit.waist(),p['RA'][0]
    fF=[([(-1.0*ax,zw+.034),(-.72*ax,zw+.004),(-.30*ax,zw-.016)],.0130,.0085),([(1.0*ax,zw+.012),(.76*ax,zw-.012),(.44*ax,zw-.022)],.0120,.0075),([(.98*ax,z1+.004),(.72*ax,z1-.034),(.50*ax,z1-.066)],.0110,.0050)]
    fB=[([(-.96*ax,zw+.030),(-.35*ax,zw-.002),(.35*ax,zw-.004),(.96*ax,zw+.024)],.0140,.0080)]; return fF,fB
def wrap(p,V,ID,surf):
    """起始摆位：裁片绕身体摆好，缝口已经对上；布的静止长度仍是平片"""
    W=V.copy(); z0=p['HEM']; nd,na,nn,ns=p['ND'],p['NA'],p['NN'],p['NS']; j,d=p['A0'],p['AD']; n=np.array((-d[2],0,d[0]))
    ap=np.array((p['RA'][0]-.005,p['A0'][1]-.002,p['APZ'])); tip=np.array((p['TIP']-.003,fit.YS+.001,p['TZ'])); AH={}
    for k,ft in(('F',1),('B',0)):
        sy=-1 if ft else 1; q=quarter(p['RH'][0],p['RH'][1 if ft else 2]); q=quarter(p['RH'][0]-p['HI'],p['RH'][1 if ft else 2]-p['HI']); hem=resample(np.stack([q[:,0],p['YC']+sy*q[:,1],0*q[:,0]+z0],1),nn+ns)      # 下摆比衣身收进 HI，衣身鼓出来搁在裙腰上
        import skirt as sk; bp,_=sk.ring(sk.ZW); c0=np.array((0,-.02 if fit.OLD else fit.YC)); an=lambda q:np.arctan2(q[:,0]-c0[0],-(q[:,1]-c0[1])); o_=np.argsort(an(bp)); rb=np.interp(an(hem),an(bp)[o_],np.linalg.norm(bp-c0,axis=1)[o_])+p['HB']; q2=hem[:,:2]-c0; r2=np.linalg.norm(q2,axis=1); hem[:,:2]=c0+q2*(np.maximum(r2,rb)/r2)[:,None]
        if ft:                                                # 前下摆搁在裙腰上时中间拱起两处，竖褶从这里往上
            p['_rp']=lambda x,p=p: p['RP']*sum(h*np.exp(-((x-x0)/w)**2) for x0,w,h in((.027,.016,1),))
        nk=neckline(p,surf,nn,ft); T=np.r_[nk,lerp(nk[-1],tip,ns)[1:]]
        ah=bez(ap,(p['A0'][0]+.011,p['A0'][1]+(-.098 if ft else .088),1.150+fit.DZ),tip,na); AH[k]=ah
        R=np.r_[lerp(hem[-1],ap,nd),ah[1:]]; L=bez(hem[0],((0,hem[0,1],1.05) if ft else (0,.068 if fit.OLD else fit.back(1.12+fit.DZ)+.012,1.12+fit.DZ)),nk[0],nd+na)
        G=relax(coons(L,R,hem,T),30); W[ID[k]]=np.concatenate([G[:,:0:-1]*(-1,1,1),G],1)
    th=np.linspace(np.pi,0,na+1)[:,None]; h=(1+np.cos(th))/2
    for k,sy in(('F',-1),('B',1)):
        kL=(STY['SL'] if p.get('SL_auto') else p['SL'])/.186; kR=p['SLW']/.148; cu=j+d*((.158*(1-h)+.132*h)*(kL*1.12-.12))+n*((.040*(1-h)+.056*h)*kR*np.cos(th))+np.array((0,sy,0))*(.058*kR*np.sin(th)); cap=AH[k]
        G=relax(coons(cap,cu,lerp(cap[0],cu[0],p['NL']),lerp(cap[-1],cu[-1],p['NL'])),30)
        for s,sx in(('L',1),('R',-1)): W[ID['S'+k+s]]=G*(sx,1,1)
    return W
def pins(p,ID): 
    """钉住：领口一圈（缝在领座上）；下摆的两侧和后面（搁在裙腰上），前中一段放开"""
    n=p['NN']; m=n+p['NS']; 
    if STYLE=='tee' and N_: return np.r_[ID['F'][-1,m-n:m+n+1],ID['B'][-1,m-n:m+n+1]]                       # 白短袖：只有领口固定，下摆自然垂
    c=np.arange(2*m+1); fr=np.abs(c-m)>m*p['FREE']; return np.r_[ID['F'][0][fr],ID['B'][0],ID['F'][-1,m-n:m+n+1],ID['B'][-1,m-n:m+n+1]]
if __name__=='__main__':
    v,f,s,ID=build(PRM); print(v.shape,f.shape,s.shape); print({k:(np.round(v,4) if not isinstance(v,int) else v) for k,v in PRM.items()}) 
