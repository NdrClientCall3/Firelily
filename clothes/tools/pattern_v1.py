# 上衣裁片（纯 numpy）。教程 A1-A4：前片、后片、袖片都是平的四边格，只有缝合边把它们连起来
import numpy as np
# ---- 裁片尺寸：全部由 fit.py 按素体截面算，这里只写松量和款式 ----
import fit
STY=dict(NECK=.058, NKB=-.006, V_Z=1.154, NK_X=.052, EASE=.985,              # 平片领口半宽、V 尖高度、颈侧点、横向松量
 SL=.186, SLA=62, SLW=.150, GAP=.03, YF=-.185, YB=.105,            # 袖长（上缘）、袖子和竖直的夹角、袖口半围
 NN=14, NS=14, NA=28, ND=22, NL=22)                               # 领口、肩、袖窿、侧缝、袖长 的格数
def quarter(a,b,n=300,e=.75):
    t=np.linspace(0,np.pi/2,n); return np.stack([a*np.sin(t)**e,b*np.cos(t)**e],1)
def plen(p): return np.linalg.norm(np.diff(p,axis=0),axis=1).sum()
def auto(**kw):
    p=dict(STY); p.update({k:v for k,v in kw.items() if k in STY}); d=fit.shirt(); z0=p['HEM']=d['HEM']; yc=p['YC']=-.030
    a,f,b=d['ring_hem']; p['RH']=(a,yc-f,b-yc); a2,f2,b2=d['ring_arm']; p['RA']=(a2,yc-f2,b2-yc)
    A,D=d['SH'],fit.AD; p['A0'],p['AD']=np.array((A[0],-.010,A[2])),np.array((D[0],0,D[2]))/np.hypot(D[0],D[2])
    p['APZ']=min(1.085,A[2]-(a2+.047-A[0])*(-D[2]/D[0])); p['SIDE']=p['APZ']-z0-.003
    for k,h,ah in(('F',p['RH'][1],p['RA'][1]),('B',p['RH'][2],p['RA'][2])): p['WH'+k]=plen(quarter(a,h))*p['EASE']; p['WA'+k]=plen(quarter(a2,ah))*p['EASE']*(.97 if k=='F' else .93)
    x=p['NK_X']; p['TIP']=d['XT']+.002; e=lambda fr:max(fit.path(.05,fr,z0),fit.path(.06,fr,z0))+.004; g=lambda fr:min(fit.path(.10,fr,z0),fit.path(.09,fr,z0))-.010
    p['F_NECK'],p['B_NECK'],p['F_TIP'],p['B_TIP']=e(1),e(0)-.004,g(1),g(0); p['F_V']=p['V_Z']-z0+.003; p['B_MID']=1.267-z0+.004
    p['NKZ']=fit.top(x)+.008; p['TZ']=fit.top(d['XT'])+.009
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
    mid=(0,z+(p['F_V'] if front else p['B_MID'])); K='F' if front else 'B'; arm=(p['WA'+K],z+p['SIDE']); hem=(p['WH'+K],z)
    nk=bez(mid,(.030,mid[1]+(neck[1]-mid[1])*.46),neck,p['NN']) if front else bez(mid,(neck[0]*.85,mid[1]-.001),neck,p['NN'])
    T=np.r_[nk,lerp(neck,tip,p['NS'])[1:]]
    ah=bez(arm,(tip[0]-(.006 if front else .015),arm[1]+.045),tip,p['NA'])                # 袖窿：腋下往里弯一点再上到肩点
    Rr=np.r_[lerp(hem,arm,p['ND']),ah[1:]]
    B=lerp((0,z),hem,p['NN']+p['NS']); L=lerp((0,z),mid,p['ND']+p['NA'])
    return relax(coons(L,Rr,B,T),60),ah
def sleeve(p,ah,front):
    """袖片：一边和袖窿点数一样，斜摆在上臂外侧"""
    a=np.radians(p['SLA']); d=np.array((np.sin(a),-np.cos(a))); q=np.array((-np.cos(a),-np.sin(a))); cap=ah+np.array((p['GAP'],0))
    o=cap[-1]+d*p['SL']; cuff=lerp(o+q*p['SLW'],o,p['NA'])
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
    NK=np.array([(0,surf(0,p['V_Z'])-.0085,p['V_Z']),(p['NK_X'],-.004,p['NKZ']),(0,.057,1.267)])      # 钉点：V 尖、颈侧、后领中
    if front:
        q=resample(bez(NK[0],(.021,-.110,1.226),NK[1],60),n)
        for k in range(1,n):
            y=surf(q[k,0],q[k,2]); 
            if y is not None: q[k,1]=min(q[k,1],y-.008)
        for _ in range(3): q[1:-1,1]=.25*q[:-2,1]+.5*q[1:-1,1]+.25*q[2:,1]
        return q
    a=np.linspace(0,np.pi/2,n+1); return np.stack([NK[1,0]*np.sin(a)**.95,NK[2,1]+(NK[1,1]-NK[2,1])*(1-np.cos(a)),NK[2,2]+(NK[1,2]-NK[2,2])*(1-np.cos(a))**1.0],1)
def wrap(p,V,ID,surf):
    """起始摆位：裁片绕身体摆好，缝口已经对上；布的静止长度仍是平片"""
    W=V.copy(); z0=p['HEM']; nd,na,nn,ns=p['ND'],p['NA'],p['NN'],p['NS']; j,d=p['A0'],p['AD']; n=np.array((-d[2],0,d[0]))
    ap=np.array((p['RA'][0]-.005,-.012,p['APZ'])); tip=np.array((p['TIP']-.003,-.003,p['TZ'])); AH={}
    for k,ft in(('F',1),('B',0)):
        sy=-1 if ft else 1; q=quarter(p['RH'][0],p['RH'][1 if ft else 2]); hem=resample(np.stack([q[:,0],p['YC']+sy*q[:,1],0*q[:,0]+z0],1),nn+ns)
        nk=neckline(p,surf,nn,ft); T=np.r_[nk,lerp(nk[-1],tip,ns)[1:]]
        ah=bez(ap,(p['A0'][0]+.011,-.108 if ft else .078,1.150),tip,na); AH[k]=ah
        R=np.r_[lerp(hem[-1],ap,nd),ah[1:]]; L=bez(hem[0],((0,hem[0,1],1.05) if ft else (0,.068,1.12)),nk[0],nd+na)
        G=relax(coons(L,R,hem,T),30); W[ID[k]]=np.concatenate([G[:,:0:-1]*(-1,1,1),G],1)
    th=np.linspace(np.pi,0,na+1)[:,None]; h=(1+np.cos(th))/2
    for k,sy in(('F',-1),('B',1)):
        cu=j+d*(.158*(1-h)+.132*h)+n*((.040*(1-h)+.056*h)*np.cos(th))+np.array((0,sy,0))*(.058*np.sin(th)); cap=AH[k]
        G=relax(coons(cap,cu,lerp(cap[0],cu[0],p['NL']),lerp(cap[-1],cu[-1],p['NL'])),30)
        for s,sx in(('L',1),('R',-1)): W[ID['S'+k+s]]=G*(sx,1,1)
    return W
def pins(p,ID): 
    n=p['NN']; m=n+p['NS']; return np.r_[ID['F'][-1,m-n:m+n+1],ID['B'][-1,m-n:m+n+1]]
if __name__=='__main__':
    v,f,s,ID=build(PRM); print(v.shape,f.shape,s.shape); print({k:(np.round(v,4) if not isinstance(v,int) else v) for k,v in PRM.items()}) 
