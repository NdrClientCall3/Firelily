# 把 fem.py 的目标形状换算成修正形变（静止空间的位移），写 correctives.json 和 tmp/k.npz（控制网位移 KC、细分后位移 KH）
import sys,glob; from core import *; from poses import *; from fem import tbl,WH; from scipy.sparse.linalg import splu
ST=dict(elbow=('el',[45,90,130]),knee=('kn',[45,90,120]),hip=('hip',[30,60,90,110]),up=('up',[90,135,165]),fwd=('fw',[90]),ankle=('an',[40]),wrist=('wr',[-60,60]))
F_=FQ; E=np.unique(np.sort(np.concatenate([F_[:,[0,1]],F_[:,[1,2]],F_[:,[2,3]],F_[:,[3,0]]]),1),axis=0); AD=sp.coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(NHI,NHI)).tocsr(); DG=np.asarray(AD.sum(1)).ravel()
LP=sp.diags(1/DG)@AD-sp.eye(NHI); SS=S.T@S; Lc=(LP@S); FIT=splu((SS+.02*(Lc.T@Lc)+1e-4*sp.eye(N)).tocsc())
sw=np.load(TP+'/w.npz')['sw']; mi=mirh()
def smooth(d,it,k=.5):
    for _ in range(it): d=d+k*(LP@d)
    return d
def share():
    """左右两条腿（胳膊）各管多少：中线附近各半，腿上全归自己那边"""
    x=HI0[:,0]; t=WH[:,BI['thighL']]+WH[:,BI['shinL']]+WH[:,BI['uarmL']]; o=WH[:,BI['thighR']]+WH[:,BI['shinR']]+WH[:,BI['uarmR']]; s=SM(x,-.035,.035); q=np.clip(t+o,0,1); return s*(1-q)+np.where(x>0,1,0)*q*SM(abs(x),0,.004)+.5*q*(1-SM(abs(x),0,.004))
def delta(j,a):
    f=TP+'/f_%s_%d.npz'%(j,a)
    if not os.path.exists(f): return None
    z=np.load(f); t=tbl(j,a); Rm,tm=fk(t['pose']); d=np.zeros((NHI,3)); v=z['V']; A,tt=blend(WH[v],Rm,tm); L_=np.einsum('nij,nj->ni',A,HI0[v])+tt; d[v]=np.einsum('nij,nj->ni',np.linalg.inv(A),z['T']-L_)*z['fade'][:,None]
    if t.get('mid'):                                # 左半解出来，镜像补右半，再按份额分给左右两个形变
        r=d[mi]*[-1,1,1]; l=HI0[:,0]>=-1e-9; d=np.where(l[:,None],d,r); d[abs(HI0[:,0])<1e-6,0]=0
    d=smooth(d,3); 
    if t.get('mid'): d=d*share()[:,None]
    c=FIT.solve(S.T@d); c[np.abs(c).max(1)<6e-5]=0; return c
def build():
    KC,keys={},{}
    for j,(nm,angs) in ST.items():
        C=[(a,delta(j,a)) for a in angs]; C=[(a,c) for a,c in C if c is not None]
        if not C: continue
        b=tbl(j,C[0][0])['bone']; tw=(TL[b]-HD[b]) if b[:4] in('uarm','thig') else None; tw=None if tw is None else tw/np.linalg.norm(tw); V={a:rotvec(tbl(j,a)['pose'][b],tw) for a,_ in C}
        AXV=axes(); ax=AXV.get(j); ax=V[C[-1][0]]/np.linalg.norm(V[C[-1][0]]) if ax is None else ax; an={a:float(V[a]@ax) for a in V}
        neg=[(a,c) for a,c in C if an[a]<0]; pos=[(a,c) for a,c in C if an[a]>=0]
        for sg_,L in((-1,neg),(1,pos)):
            L=sorted(L,key=lambda q:abs(an[q[0]])); st=0. if j not in('up','fwd') else START[j]
            for i,(a,c) in enumerate(L):
                p=abs(an[L[i-1][0]]) if i else st; q=abs(an[a]); cv=[[p,0.],[q,1.]]
                if i+1<len(L): cv.append([abs(an[L[i+1][0]]),0.])
                k='%s%d'%(nm,abs(a)) if sg_>0 else '%sN%d'%(nm,abs(a)); KC[k+'L']=c; keys[k+'L']=dict(bone=b,axis=[round(x,5) for x in web(ax*sg_)],curve=[[round(u,2),v] for u,v in cv])
    for k in list(KC): KC[k[:-1]+'R']=KC[k][MIR]*[-1,1,1]; x=keys[k]; keys[k[:-1]+'R']=dict(bone=x['bone'][:-1]+'R',axis=[x['axis'][0],-x['axis'][1],-x['axis'][2]],curve=x['curve'])
    return KC,keys
START=dict(up=12.,fwd=12.)
def axes():
    """抬臂侧和前伸互不串：两根轴取成对偶"""
    g=lambda j,a:(lambda b,t:rotvec(t['pose'][b],(TL[b]-HD[b])/np.linalg.norm(TL[b]-HD[b])))('uarmL',tbl(j,a)); u,f=g('up',90),g('fwd',90); u_=u-f*(u@f)/(f@f); f_=f-u*(f@u)/(u@u); return dict(up=u_/np.linalg.norm(u_),fwd=f_/np.linalg.norm(f_))
def save():
    KC,keys=build(); names=list(KC); np.savez(TP+'/k.npz',names=np.array(names),KC=np.array([KC[k] for k in names]).astype(np.float32))
    json.dump({'说明':'网页坐标。骨头相对静止的局部转动化成轴角（上臂、大腿先去掉自转），点乘 axis 得角度，在 curve 折线 [角度,值] 上插值。每个关节分几段角度，各段互相接力。','keys':keys},open(OD+'/correctives.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
    for k in names:
        if k[-1]=='L': print(k,keys[k]['bone'],keys[k]['curve'],'最大位移 mm %.1f'%(np.linalg.norm(KC[k],axis=1).max()*1e3),'点',int((np.abs(KC[k]).max(1)>0).sum()))
if __name__=='__main__': save()
