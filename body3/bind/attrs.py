# 点属性（细分点上算，低面取前 N 点）：part 分区、_ON 描边方向×粗细、_SB 明暗偏置、_BK 描边后推、_PN 只算明暗用的平顺法线。写 tmp/a.npz
from core import *; from scipy.spatial import cKDTree
w=np.load(TP+'/w.npz'); W=w['WH']; X=HI0; N_=vnormals(X); mi=mirh(); un=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12); mk=np.load(TP+'/rig.npz'); fb=[f+str(k) for f in('ix','md','rg','lt','th') for k in(1,2,3)]
gr=lambda L:W[:,[BI[b+s] for b in L for s in 'LR']].sum(1); one=lambda L:W[:,[BI[b] for b in L]].sum(1)
F=FQ; E=np.unique(np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,3]],F[:,[3,0]]]),1),axis=0); AD=sp.coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(NHI,NHI)).tocsr(); DI=sp.diags(1/np.asarray(AD.sum(1)).ravel())@AD
def avg(v,it,m=None,k=.5):
    for _ in range(it): q=v+k*(DI@v-v); q=un(q) if v.ndim>1 else q; v=q if m is None else np.where(m[:,None] if v.ndim>1 else m,q,v)
    return v
# 分区：哪组骨头管得多就算哪一块
G=np.stack([one(['chest','spine']),one(['hips']),gr(['clav'])*0+gr(['uarm']),gr(['farm','ftw']),gr(['hand']+fb),gr(['thigh']),gr(['shin']),gr(['foot','toe']),one(['neck','head'])],1); G[:,0]+=gr(['clav']); part=G.argmax(1)+1
nail=np.zeros(NHI,bool); nail[np.unique(FQ[MATQ==2])]=True
# 描边粗细：1；指尖趾尖收到一半；对面 5 毫米内就是另一片皮肤的地方（指缝趾缝）很细；甲片 0
TK=np.ones(NHI); SB=np.full(NHI,.5); BK=np.ones(NHI)
for b in fb:
    if b[-1]!='3': continue
    for s in 'LR': j=BI[b+s]; a=TL[b+s]-HD[b+s]; t=(X-HD[b+s])@a/(a@a); m=W[:,j]>.5; TK[m]=np.minimum(TK[m],1-.5*SM(t[m],.35,1.))
for s in 'LR': j=BI['toe'+s]; m=W[:,j]>.5; y=X[m]@un(TL['toe'+s]-HD['toe'+s]); TK[m]=np.minimum(TK[m],1-.45*SM(y,y.max()-.022,y.max()-.004))
ext=gr(['hand','foot','toe']+fb)>.5; ei=np.nonzero(ext)[0]; kt=cKDTree(X[ei]); gap=np.zeros(NHI)
for i,L in zip(ei,kt.query_ball_point(X[ei],.0065)):
    q=X[ei[L]]-X[i]; d=q@N_[i]; o=(N_[ei[L]]@N_[i]<-.35)&(d>.0002)&(d>.75*np.linalg.norm(q,axis=1)); 
    if o.any(): gap[i]=1-SM(d[o].min(),.0028,.0062)
gap=np.maximum(avg(gap,2),gap*.7); TK*=1-.85*gap; SB-=.08*gap; TK[nail]=0; TK=np.where(nail,0,avg(TK,1)); BK[gr(['hand','toe']+fb)>.5]=1.3; BK[nail]=2
nz=X[:,2].max(); SB=np.where(one(['neck','head'])>.5,np.minimum(SB,.5-.5*SM(X[:,2],nz-.028,nz-.002)),SB)      # 脖子上段压暗，和头的脖子影接上
# 平顺法线：四肢绕骨头中线的圆柱；掌是扁圆柱；手指绕指节；躯干、脚是真实法线反复平均。按权重混合再抹匀
def cyl(b,ab=None):
    a=un(TL[b]-HD[b]); q=X-HD[b]; q=q-(q@a)[:,None]*a
    if ab is not None: k,(u,su),(v,sv)=ab; q=(q@u)[:,None]*u/su**2+(q@v)[:,None]*v/sv**2
    return un(q)
hand=mk['hand']; torso=gr(['clav'])+one(['chest','spine','hips','neck','head']); body=torso>.2; Ts=avg(N_,40,body); Fs=avg(N_,45,gr(['foot','toe'])>.3)
O=Ts*torso[:,None]+Fs*gr(['foot','toe'])[:,None]
lc={}                                               # 中线用骨头直线会偏，量一下每段截面形心，肢体按真实中线
def limb(b,k=9):
    j=BI[b]; a=un(TL[b]-HD[b]); L=np.linalg.norm(TL[b]-HD[b]); s=(X-HD[b])@a/L; own=W[:,j]+(W[:,BI['ftw'+b[-1]]] if b[:4]=='farm' else 0); t=np.linspace(.12,.9,k); c=[]
    for q in t: m=(own>.5)&(abs(s-q)<.07); u=X[m]-HD[b]-np.outer((X[m]-HD[b])@a,a); c.append(HD[b]+a*q*L+(u.max(0)+u.min(0))/2 if m.sum()>8 else HD[b]+a*q*L)
    c=np.array(c); C=np.stack([np.interp(s,t,c[:,d]) for d in range(3)],1); q=X-C; q-=(q@a)[:,None]*a; return un(q)
for s in 'LR':
    sx=np.array([1,1,1.]) if s=='L' else np.array([-1,1,1.])
    for b in('uarm','thigh','shin'): O+=limb(b+s)*W[:,[BI[b+s]]]
    O+=limb('farm'+s)*(W[:,[BI['farm'+s]]]+W[:,[BI['ftw'+s]]])
    O+=cyl('hand'+s,(0,(hand[2]*sx,.030),(hand[3]*sx,.0135)))*W[:,[BI['hand'+s]]]
    for b in fb: O+=cyl(b+s)*W[:,[BI[b+s]]]
O=un(O); O=un(O*.94+N_*.06); lim=gr(['uarm','farm','ftw','thigh','shin','hand','foot','toe']+fb); O=avg(O,10); r=gr(fb)>.5; O=avg(O,10,~r); O=np.where(nail[:,None],un(.5*O+.5*N_),O); O=un((O+O[mi]*[-1,1,1])/2)
# 网格原来带的 _SB（脚上画的明暗，0.5 中性；没画过的是 0）叠加上去，_BL 原样带走
o_=R['SB'].copy(); o_[(o_==0)|(PH[:,2]>1.2)]=.5; o_=S@o_[idx]-.5; SB=np.clip(SB+o_,0,1); BL=S@R['BL'][idx]; print('原有明暗叠加',int((abs(o_)>.01).sum()),'点，最深 %.2f'%o_.min(),'_BL 最大 %.2f'%BL.max())
np.savez(TP+'/a.npz',BL=BL,part=part.astype(np.int32),ON=N_*TK[:,None],SB=SB,BK=BK,PN=O); print('分区点数',np.bincount(part)[1:],'缝',int((gap>.5).sum()),'甲',int(nail.sum()),'平顺法线和真实法线夹角 平均 %.1f'%np.degrees(np.arccos(np.clip((O*N_).sum(1),-1,1))).mean())
