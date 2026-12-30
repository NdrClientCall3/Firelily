# 把 fem.py 的目标形状换算成修正形变（静止空间的位移），写 correctives.json 和 tmp/k.npz（控制网位移 KC、细分后位移 KH）
import sys,glob; from core import *; from poses import *; from fem import tbl,WH,STAMP; from scipy.sparse.linalg import splu
ST=dict(elbow=('el',[90,45,130]),knee=('kn',[45,90,120,135]),hip=('hip',[-20,30,60,94,115]),up=('up',[10,90,135,165]),fwd=('fw',[50,90]),ankle=('an',[40]),wrist=('wr',[-60,60]))
F_=FQ; E=np.unique(np.sort(np.concatenate([F_[:,[0,1]],F_[:,[1,2]],F_[:,[2,3]],F_[:,[3,0]]]),1),axis=0); AD=sp.coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(NHI,NHI)).tocsr(); DG=np.asarray(AD.sum(1)).ravel()
LP=sp.diags(1/DG)@AD-sp.eye(NHI); SS=S.T@S; Lc=(LP@S); FIT=splu((SS+.02*(Lc.T@Lc)+1e-4*sp.eye(N)).tocsc())
sw=np.load(TP+'/w.npz')['sw']; mi=mirh()
_z=np.load(TP+'/w.npz')['seamh']; from scipy.spatial import cKDTree; _d=cKDTree(HI0[_z]).query(HI0)[0]; SEAMF=SM(_d,.004,.034)      # 脖口一圈不许动，和头才接得住
def smooth(d,it,k=.5):
    for _ in range(it): d=d+k*(LP@d)
    return d
def share():
    """左右两条腿（胳膊）各管多少：中线附近各半，腿上全归自己那边"""
    x=HI0[:,0]; t=WH[:,BI['thighL']]+WH[:,BI['shinL']]+WH[:,BI['uarmL']]; o=WH[:,BI['thighR']]+WH[:,BI['shinR']]+WH[:,BI['uarmR']]; s=SM(x,-.035,.035); q=np.clip(t+o,0,1); return s*(1-q)+np.where(x>0,1,0)*q*SM(abs(x),0,.004)+.5*q*(1-SM(abs(x),0,.004))
def shoulder(T,v,Rm,tm):
    """手垂下时把肩头外上角收圆，从脖子到上臂是一条溜肩：按皮肤朝向，朝外上方 45 度的收得最多，往上往下渐没"""
    Y=lbs(HI0,WH,{}) ; Y[v]=T; n=vnormals(Y)[v]; J=Rm[BI['uarmL']]@HD['uarmL']+tm[BI['uarmL']]; nx=np.hypot(n[:,0],n[:,2]); ph=np.degrees(np.arctan2(n[:,2],n[:,0])); d=np.linalg.norm((T-J)*[1,.8,1],axis=1)
    w=SM(ph,-32,22)*(1-SM(ph,56,90))*(1-SM(d,.060,.110))*SM(T[:,0],.070,.108)*np.clip(nx,0,1); return T-n*(SLOPE*w)[:,None]
SLOPE=.0125                                         # 最多收多少（米）
TIPV={}; TIP,TIP_S,TIP_X=.0060,.0105,.0100          # 顶多少；沿胳膊方向、横着各多宽（米）
def elbow_tip(T,v,Rm,tm,a):
    """肘尖（鹰嘴）：肘弯起来外侧的皮肤被拉长，相邻两圈点隔十几毫米，所以只认最靠外的那一圈点当尖，往外顶，左右两圈几乎不动，侧面看就是一个角。45 度开始出，伸直不受影响"""
    at=lambda b,x:Rm[BI[b]]@x+tm[BI[b]]; J=at('farmL',HD['farmL']); un_=lambda q:q/np.linalg.norm(q); up,fo=un_(at('uarmL',HD['uarmL'])-J),un_(at('farmL',TL['farmL'])-J); ax=un_(np.cross(up,fo)); e=-un_(up+fo); tau=un_(fo-up); q=T-J; near=(np.linalg.norm(q,axis=1)<.055)&(q@e>0)
    if a==90: TIPV['i']=int(v[np.nonzero(near)[0][(q[near]@e).argmax()]])
    k=int(np.nonzero(v==TIPV['i'])[0][0]); d=q-q[k]; w=np.exp(-((d@tau)/TIP_S)**2-((d@ax)/TIP_X)**2)*near; return T+(w*TIP)[:,None]*e
def unpen(T,v,p,A,B,it=14,gap=.0006):
    """两块皮肤互相扎进去的地方各退一半，退的量在网面上抹开"""
    Y=lbs(HI0,WH,p); T=T.copy(); loc=np.full(NHI,-1); loc[v]=np.arange(len(v)); ia,ib=np.nonzero(A[v])[0],np.nonzero(B[v])[0]; Ls=LP[v][:,v]
    for q in range(it):
        Y[v]=T; n=vnormals(Y)[v]; D=np.zeros_like(T); worst=0
        for a,b in((ia,ib),(ib,ia)):
            dd,i=cKDTree(T[b]).query(T[a],k=6); best=np.zeros(len(a)); nb=np.zeros((len(a),3))
            for k in range(6):
                bb=b[i[:,k]]; e=T[a]-T[bb]; s=(e*n[bb]).sum(1); lat=np.linalg.norm(e-s[:,None]*n[bb],axis=1); ok=(s<gap)&(s>-.030)&(lat<.006)&((n[a]*n[bb]).sum(1)<-.1)&(np.linalg.norm(HI0[v[a]]-HI0[v[bb]],axis=1)>.016); m=ok&(gap-s>best); best[m]=(gap-s)[m]; nb[m]=n[bb][m]
            D[a]+=nb*best[:,None]*.5; worst=max(worst,best.max())
        if worst<gap*1.5: break
        for _ in range(2): D=np.where((np.abs(D).max(1)>0)[:,None],D+.25*(Ls@D),D+.5*(Ls@D))
        T+=D
    print('  互穿退让：轮数',q+1,'剩 mm %.1f'%(worst*1e3)); return T
HIK={}                                              # 细分点上的位移直接存，不经过控制网，折缝才贴得准；低面版用控制网那份
def delta(j,a):
    f=TP+'/f_%s_%d.npz'%(j,a)
    if not os.path.exists(f): return None
    z=dict(np.load(f))
    if 'stamp' not in z or str(z['stamp'])!=STAMP: print('过期，不用：',os.path.basename(f),'（形状或关节变过，重跑 fem.py %s %d）'%(j,a)); return None
    t=tbl(j,a); Rm,tm=fk(t['pose']); d=np.zeros((NHI,3)); v=z['V']; A,tt=blend(WH[v],Rm,tm); Tz=z['T']
    if j=='up' and a==10: Tz=shoulder(Tz,v,Rm,tm)
    dt=np.zeros((NHI,3))
    if j=='elbow' and a>=90: dt[v]=np.einsum('nij,nj->ni',np.linalg.inv(A),elbow_tip(Tz,v,Rm,tm,a)-Tz)      # 尖单独算、不抹，抹了就钝
    grp=lambda L:WH[:,[BI[b] for b in L]].sum(1)
    if j=='hip' and a>=60: Tz=unpen(Tz,v,t['pose'],grp(['thighL'])>.5,grp(['hips','spine','chest'])>=.5)
    if j=='up' and a>=90: Tz=unpen(Tz,v,t['pose'],grp(['uarmL','farmL','ftwL'])>.5,grp(['uarmL','farmL','ftwL'])<=.5)
    L_=np.einsum('nij,nj->ni',A,HI0[v])+tt; d[v]=np.einsum('nij,nj->ni',np.linalg.inv(A),Tz-L_)*z['fade'][:,None]
    if t.get('mid'):                                # 左半解出来，镜像补右半，再按份额分给左右两个形变
        r=d[mi]*[-1,1,1]; l=HI0[:,0]>=-1e-9; d=np.where(l[:,None],d,r); d[abs(HI0[:,0])<1e-6,0]=0
    d=smooth(d,1)+dt
    if t.get('mid'): d=d*share()[:,None]
    d*=SEAMF[:,None]; c=FIT.solve(S.T@d); c[np.abs(c).max(1)<6e-5]=0; c*=SM(cKDTree(HI0[_z]).query(HI0[:N])[0],.004,.034)[:,None]; d[np.abs(d).max(1)<4e-5]=0; HIK[(j,a)]=d; return c
def build():
    KC,keys={},{}; global KHI; KHI={}
    for j,(nm,angs) in ST.items():
        C=[(a,delta(j,a)) for a in angs]; C=[(a,c) for a,c in C if c is not None]
        if not C: continue
        b=tbl(j,C[0][0])['bone']; tw=(TL[b]-HD[b]) if b[:4] in('uarm','thig') else None; tw=None if tw is None else tw/np.linalg.norm(tw); V={a:rotvec(tbl(j,a)['pose'][b],tw) for a,_ in C}
        AXV=axes(); ax=AXV.get(j); ax=V[C[-1][0]]/np.linalg.norm(V[C[-1][0]]) if ax is None else ax; an={a:float(V[a]@ax) for a in V}
        neg=[(a,c) for a,c in C if an[a]<0]; pos=[(a,c) for a,c in C if an[a]>=0]
        for sg_,L in((-1,neg),(1,pos)):
            L=sorted(L,key=lambda q:abs(an[q[0]])); st=0. if j not in('up','fwd') or sg_<0 else START[j]
            for i,(a,c) in enumerate(L):
                p=abs(an[L[i-1][0]]) if i else st; q=abs(an[a]); cv=[[p,0.],[q,1.]]
                if i+1<len(L): cv.append([abs(an[L[i+1][0]]),0.])
                if j=='up' and a==10: cv=[[0.,0.],[7.,1.]]      # 手自然垂着（肩略放低）时就要全出来
                k='%s%d'%(nm,abs(a)) if sg_>0 else '%sN%d'%(nm,abs(a)); KC[k+'L']=c; KHI[k+'L']=HIK[(j,a)]; keys[k+'L']=dict(bone=b,axis=[round(x,5) for x in web(ax*sg_)],curve=[[round(u,2),v] for u,v in cv])
    for k in list(KC): KC[k[:-1]+'R']=KC[k][MIR]*[-1,1,1]; KHI[k[:-1]+'R']=KHI[k][mi]*[-1,1,1]; x=keys[k]; keys[k[:-1]+'R']=dict(bone=x['bone'][:-1]+'R',axis=[x['axis'][0],-x['axis'][1],-x['axis'][2]],curve=x['curve'])
    return KC,keys
START=dict(up=12.,fwd=12.)
def axes():
    """抬臂侧和前伸互不串：两根轴取成对偶"""
    g=lambda j,a:(lambda b,t:rotvec(t['pose'][b],(TL[b]-HD[b])/np.linalg.norm(TL[b]-HD[b])))('uarmL',tbl(j,a)); u,f=g('up',90),g('fwd',90); u_=u-f*(u@f)/(f@f); f_=f-u*(f@u)/(u@u); return dict(up=u_/np.linalg.norm(u_),fwd=f_/np.linalg.norm(f_))
def save():
    KC,keys=build(); names=list(KC); np.savez(TP+'/k.npz',names=np.array(names),KC=np.array([KC[k] for k in names]).astype(np.float32),KH=np.array([KHI[k] for k in names]).astype(np.float32))
    json.dump({'说明':'网页坐标。骨头相对静止的局部转动化成轴角（上臂、大腿先去掉自转），点乘 axis 得角度，在 curve 折线 [角度,值] 上插值。每个关节分几段角度，各段互相接力。','keys':keys},open(OD+'/correctives.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
    for k in names:
        if k[-1]=='L': print(k,keys[k]['bone'],keys[k]['curve'],'最大位移 mm %.1f'%(np.linalg.norm(KC[k],axis=1).max()*1e3),'点',int((np.abs(KC[k]).max(1)>0).sum()))
if __name__=='__main__': save()
