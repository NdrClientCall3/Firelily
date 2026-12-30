# 白短裤：前后左右四片（教程 A 的裤子段 631–913 秒：方片加裆弯，缝裆、缝内外侧，再套腰头）。尺寸全部从身体截面量
import numpy as np, fit
from pattern import coons,relax,lerp,bez,resample,plen,quarter
from lib import BD
_b=np.load(BD+'body.npz'); _v=_b['v'][np.isin(_b['part'],(2,6,7))]
STY=dict(HEM=.602,TOP=.950,GAP=.012,EASE=1.02,DROP=.012,WB=(.946,.976), NN=20,NC=18,NL=22)
if not fit.OLD: STY.update(TOP=.928,WB=(.916,.946),WE=.0066,HEM=.610,GAP=.0120,EASE=1.04,HE=.17,FL=.016,ARC=.009)    # 裤口高、腰线、裤口离腿、松量、裆放低、腰头、横格、裆以上格、裆以下格
def thigh(z):
    q=_v[(np.abs(_v[:,2]-z)<np.maximum(.012,np.sort(np.abs(_v[:,2]-z))[60]+.001))&(_v[:,0]>.002)]; return np.array(((q[:,0].min()+q[:,0].max())/2,(q[:,1].min()+q[:,1].max())/2,np.ptp(q[:,0])/2,np.ptp(q[:,1])/2))
def crotch():
    """两腿分开的高度：从胯往下找，中线上第一次没有身体的地方"""
    m=np.abs(_v[:,0]); 
    for z in np.arange(.80,.58,-.004):
        q=m[np.abs(_v[:,2]-z)<.010]
        if len(q) and q.min()>.0025: return float(z+.006)
    return .66
def auto(**k):
    p=dict(STY); p.update(k); p['ZC']=crotch()-p['DROP']; zc=p['ZC']; w,f,b=fit.sec(p['TOP']); hw,hf,hb=fit.sec(.72 if zc<.72 else zc+.03); t=thigh(p['HEM']+.01); t2=thigh(zc-.02)
    g=p['GAP']; p['leg']=np.array((max(t[0],t[2]+g+.0025),t[1],t[2]+g*.8,t[3]+g)); p['leg0']=np.array((max(t2[0],t2[2]+.009),t2[1],t2[2]+.0085,t2[3]+.010))
    p['yc']=(hf+hb)/2; we=p.get('WE',.0068); p['waist']=(w+we,p['yc']-(f-we),(b+we)-p['yc']); p['hip']=(hw+.0095,p['yc']-(hf-.0095),(hb+.0095)-p['yc']); return p
def hug(p,q,z,w):
    """把腰上的一圈收到身体真实截面外 WE 处，w 是收的程度"""
    c=np.array(fit._h['c'],float); d=q-c; r=np.linalg.norm(d,axis=1); i=np.interp(z,fit._h['z'],np.arange(len(fit._h['z']))); k=min(int(i),len(fit._h['z'])-2); h=fit._h['r'][k]*(1-i+k)+fit._h['r'][k+1]*(i-k); h=.5*(h+h[::-1])
    for _ in range(60): h[1:-1]=.25*h[:-2]+.5*h[1:-1]+.25*h[2:]
    t=np.interp(np.arctan2(d[:,0],-d[:,1]),fit._h['th'],h)+p['WE']; return c+d/r[:,None]*(r*(1-w)+t*w)[:,None]
def rings(p,n,front):
    """每一行的 3D 摆位（她左半边）：腰→胯是半圈的四分之一，过裆后是绕腿的半圈。返回 [行(下→上), 列(中/内侧→外侧)]"""
    sy=-1 if front else 1; a=np.linspace(0,np.pi/2,200); out=[]; zs=np.r_[np.linspace(p['HEM'],p['ZC'],p['NL']+1),np.linspace(p['ZC'],p['TOP'],p['NC']+1)[1:]]; zh=.735
    for z in zs:
        if z<=p['ZC']+1e-9:
            t=(p['ZC']-z)/(p['ZC']-p['HEM']); c=p['leg0']*(1-t)+p['leg']*t; th=np.linspace(0,np.pi,300); q=np.stack([c[0]-c[2]*np.cos(th),c[1]+sy*c[3]*np.sin(th)**.9],1)
        else:
            t=np.clip((z-zh)/(p['TOP']-zh),0,1); t=t*t*(3-2*t); k=1 if front else 2; A=p['hip'][0]*(1-t)+p['waist'][0]*t; B=p['hip'][k]*(1-t)+p['waist'][k]*t; q=np.stack([A*np.sin(a)**.8,p['yc']+sy*B*np.cos(a)**.8],1)
            if not fit.OLD: q=hug(p,q,z,float(np.clip((z-.84)/(p['TOP']-.84),0,1)**1.5))
            s=np.clip((p['ZC']+.05-z)/.05,0,1); q[:,1]=q[:,1]*(1-0*s)
            if s>0:                                                # 裆弯：中线往里收到两腿之间
                w=np.clip(1-np.linspace(0,1,len(q))/.45,0,1)**1.5*s**1.6; q[:,1]=q[:,1]*(1-w)+(p['leg0'][1])*w
        out.append(np.c_[resample(q,n),np.full(n+1,z)])
    return np.array(out)
def build(p):
    """平片：横向用每行 3D 弧长，竖向用外侧缝实长；裆弯、内侧缝自然落在左边界上"""
    V=[];F=[];W=[];ID={}; n=p['NN']
    for fr,k in((1,'F'),(0,'B')):
        G=rings(p,n,fr); L=np.array([plen(r) for r in G])*p['EASE']; side=np.r_[0,np.cumsum(np.linalg.norm(np.diff(G[:,-1],axis=0),axis=1))]
        ext=np.interp(G[:,0,2],[p['ZC']-.02,p['ZC'],p['ZC']+.05],[1,.9,0])*0
        P=np.zeros(G.shape[:2]+(2,)); x=np.linspace(0,1,n+1)[None]; L=L*(1+p.get('HE',0)*np.clip((p['ZC']+.03-G[:,0,2])/(p['ZC']+.03-p['HEM']),0,1)); P[...,0]=-L[:,None]*(1-x);      # 裤腿往下放宽，裤口自己起伏
        P[...,1]=side[:,None]+p.get('ARC',0)*(np.clip((p['ZC']+.02-G[:,0,2])/(p['ZC']+.02-p['HEM']),0,1)[:,None]**1.5)*(x**2-.25*(1 if fr else -.6)*(1-x)*x*4)      # 裤口外侧略高、前后略有起伏
        for s,sx in(('L',1),('R',-1)):
            N0=sum(map(len,V)); m=G.shape[0]; I=N0+np.arange(m*(n+1)).reshape(m,n+1); ID[k+s]=I; V.append(np.c_[P[...,0].ravel()*sx+sx*.3,np.full(m*(n+1),-.2 if fr else .15),P[...,1].ravel()+p['HEM']]); W.append((G*(sx,1,1)).reshape(-1,3))
            q=np.stack([I[:-1,:-1],I[:-1,1:],I[1:,1:],I[1:,:-1]],-1).reshape(-1,4); F.append(q if (sx>0)==bool(fr) else q[:,::-1])
    nl=p['NL']; S=[]
    for s in 'LR': S+=[(ID['F'+s][:,-1],ID['B'+s][:,-1]),(ID['F'+s][:nl+1,0],ID['B'+s][:nl+1,0])]            # 外侧缝、内侧缝
    for k in 'FB': S.append((ID[k+'L'][nl:,0],ID[k+'R'][nl:,0]))                                       # 前后裆缝
    return np.concatenate(V),np.concatenate(F),np.concatenate([np.stack(x,1) for x in S]),ID,np.concatenate(W)
def legs(P,W,ID,Z0,gap,flare=0.):
    """裆以下：每一圈直接照大腿真实截面往外放 gap，两腿之间互不相碰；flare 是裤口比裆处再多放的量"""
    th=np.linspace(-np.pi,np.pi,181); U=np.stack([np.sin(th),-np.cos(th)],1); nl=P['NL']; tab=[]; W=W.copy()
    for z in Z0[ID['FL'][:nl+1,0]]:
        q=_v[(np.abs(_v[:,2]-z)<np.maximum(.010,np.sort(np.abs(_v[:,2]-z))[80]+.001))&(_v[:,0]>.001)][:,:2]; c=(q.min(0)+q.max(0))/2; h=((q-c)@U.T).max(0); tab.append((c,np.array([np.min(h[np.cos(th-t)>.2]/np.cos(th-t)[np.cos(th-t)>.2]) for t in th])))
    C=np.array([t[0] for t in tab]); R=np.array([t[1] for t in tab])
    if flare or gap>.006: C[:]=C[:1]*np.linspace(1,0,nl+1)[:,None]+C[-1:]*np.linspace(0,1,nl+1)[:,None]; kk=.6 if fit.OLD else .25; R[:]=np.maximum(R.max(0)[None]*kk+R*(1-kk),R)       # kk 越大越直筒；现在大半跟着大腿收，显出胯和腿的弧
    for _ in range(24): R[1:-1]=.25*R[:-2]+.5*R[1:-1]+.25*R[2:]; C[1:-1]=.25*C[:-2]+.5*C[1:-1]+.25*C[2:]
    for k in ID:
        sx=1 if k[1]=='L' else -1; I=ID[k][:nl+1]; an=np.linspace(-np.pi/2,np.pi/2,I.shape[1]); an=an if k[0]=='F' else np.pi-an; an=(an+np.pi)%(2*np.pi)-np.pi
        for r in range(nl+1): rr=np.interp(an,th,R[r])+gap*np.clip(.55+.45*np.sin(an)+.35*np.abs(np.cos(an)),.35,1)+flare*(1-r/nl)*(1 if fit.OLD else np.clip(.62+.38*np.sin(an),.24,1)); W[I[r],0]=sx*np.maximum(C[r,0]+rr*np.sin(an),.0014+(0 if fit.OLD or gap<.006 else .0052*(1-r/nl))); W[I[r],1]=C[r,1]-rr*np.cos(an)
    return W
def fold_lines(p):
    """白短裤松褶的走向（正面、背面）：裆边一道斜的、裤腿一道竖的，臀下同样"""
    z0,zh=p['ZC'],p['HEM']; f1=[];f2=[]
    for sx,k,dz in((1,1,0),(-1,.85,.006)):
        f_=lambda *q:[(sx*x,z+dz) for x,z in q]
        f1+=[(f_((.026,z0+.020),(.056,z0+.040),(.094,z0+.054)),.0110,.0060*k),(f_((.070,z0-.004),(.080,(z0+zh)/2),(.086,zh-.004)),.0140,.0100*k)]
        f2+=[(f_((.030,z0+.006),(.060,z0-.004),(.094,z0+.006)),.0120,.0060*k),(f_((.050,z0-.030),(.056,(z0+zh)/2-.01),(.058,zh-.004)),.0140,.0095*k)]
    return f1,f2
def pins(p,ID): return np.concatenate([ID[k][-1] for k in ID])
def band(p,th=.0022,nz=3,n=96):
    out=[]; a=np.linspace(0,2*np.pi,n,endpoint=False); s,c=np.sin(a),np.cos(a); A,Bf,Bb=p['waist']; q=np.stack([A*np.sign(s)*np.abs(s)**.8,p['yc']-np.where(c>0,Bf,Bb)*np.sign(c)*np.abs(c)**.8],1); nn=np.stack([s/A,-c/np.where(c>0,Bf,Bb)],1); nn/=np.linalg.norm(nn,axis=1)[:,None]; q=q if fit.OLD else hug(p,q,p['TOP'],1.); up=.0008 if fit.OLD else .0024
    prof=[(-th,p['WB'][0])]+[(up,z) for z in np.linspace(*p['WB'],nz+1)]+[(-th,p['WB'][1])]; P=np.array([np.c_[q+nn*o,np.full(n,z)] for o,z in prof]); I=np.arange(len(prof)*n).reshape(-1,n); I=np.r_[I,I[:1]]; J=np.roll(I,-1,1)
    return P.reshape(-1,3),np.stack([I[:-1],J[:-1],J[1:],I[1:]],-1).reshape(-1,4)
