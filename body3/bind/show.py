# 摆姿势、套代用衣服、拼场景 npz 和出图任务
from core import *; import subprocess
from PIL import Image,ImageDraw,ImageFont
BL='D:/apps/blender/blender.exe'; TT=TP+'/'
FO=lambda s:ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',s)
MATS=['form','skin','nail','basetop','baseshorts','chair','prop','red','hair','band']
HR=np.load(TP+'/hair.npz') if os.path.exists(TP+'/hair.npz') else None
hz=np.load(TP+'/head.npz'); HP,HF,HM=hz['P'],hz['F'],hz['mat']; HMN=[str(x) for x in hz['mats']]
_ne=len(cc.edges_of(FC)); WE=np.array([(a,b) for g in FQ for a,b in((g[0],g[1]),(g[0],g[3])) if a<N])           # 控制线
def headw(P=HP):
    from neckshift import headweight; w=headweight(P,HI0[np.load(TP+'/w.npz')['seamh']]); W=np.zeros((len(P),len(BN))); W[:,BI['head']]=w; W[:,BI['neck']]=1-w; return W
_cl=None
def clothes():
    """代用短袖短裤：按静止位置圈出躯干、袖子（上臂的四成五）、裤腿（裆下 95 毫米），返回 (点, 面, 材质, 每点外扩量)，只为出图"""
    global _cl
    if _cl is None:
        W=np.load(TP+'/w.npz')['WH']; mk=np.load(TP+'/rig.npz')['marks']; zc,zw,zt=mk[1][2],mk[2][1],mk[2][2]; x=HI0; t=np.full(NHI,9.)
        for s in 'LR': a=HD['farm'+s]-HD['uarm'+s]; q=(x-HD['uarm'+s])@a/(a@a); arm=W[:,[BI[b+s] for b in('uarm','farm','ftw','hand',*[f+str(k) for f in('ix','md','rg','lt','th') for k in(1,2,3)])]].sum(1)>.5; t=np.where(arm,q,t)
        slv=t<9; ok=np.where(slv,t<.47,(x[:,2]>zc-.095)&(x[:,2]<zt-.026)); f=ok[FQ].all(1); v=np.unique(FQ[f]); mp_=np.full(NHI,-1); mp_[v]=np.arange(len(v)); up=x[FQ[f]].mean(1)[:,2]>zw-.03
        of=np.where(slv,.008+.010*np.clip(t,0,.5)/.5,np.where(x[:,2]<zw-.03,.011+.006*np.clip((zw-.03-x[:,2])/(zw-.03-zc+.095),0,1),.010)); _cl=(v,mp_[FQ[f]],np.where(up,3,4),of[v],FQ[f],f)
    return _cl
def smoothn(X,F,Nn,it=6):
    F=np.asarray(F); E=np.unique(np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,3]],F[:,[3,0]]]),1),axis=0); A=sp.coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(len(X),len(X))).tocsr(); d=np.maximum(A.sum(1),1).A if hasattr(A.sum(1),'A') else np.maximum(np.asarray(A.sum(1)),1); 
    for _ in range(it): Nn=.5*Nn+.5*(A@Nn)/d; Nn/=np.linalg.norm(Nn,axis=1,keepdims=True)+1e-12
    return Nn
def smoothp(P,F,it):
    """布面揉顺；开口边（领口、袖口、裤口）只沿开口揉，把台阶抹成顺的一圈"""
    A_=np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,3]],F[:,[3,0]]]),1); E,c=np.unique(A_,axis=0,return_counts=True); L=lambda E:sp.coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(len(P),len(P))).tocsr(); A,Bd=L(E),L(E[c==1]); d=np.asarray(A.sum(1)).ravel(); db=np.asarray(Bd.sum(1)).ravel(); e=db>0; D=sp.diags(1/np.maximum(d,1))@A; Db=sp.diags(1/np.maximum(db,1))@Bd
    for _ in range(it): P=np.where(e[:,None],P+.6*(Db@P-P),P+.5*(D@P-P))
    return P
HAIR=True
def scene(f,X,PN=None,SB=None,ON=None,BK=None,head=None,cloth=True,off=.008,wire=False,extra=(),hair=None):
    """X 细分后的身体；head (P,PN)。存 npz"""
    o={}; k=0; Nn=vnormals(X)
    def add(P,F,m,**kw):
        nonlocal k; o.update({'o%d_P'%k:P,'o%d_F'%k:F,'o%d_m'%k:m}); o.update({'o%d_%s'%(k,a):v for a,v in kw.items() if v is not None}); k+=1
    PN=Nn if PN is None else PN; SB=np.full(len(X),.5) if SB is None else SB; ON=Nn if ON is None else ON
    m=MATQ.copy(); keep=(~clothes()[5]) if cloth else np.ones(len(m),bool); m=np.where((m==0)&cloth,1,m); add(X,FQ[keep],m[keep],pn=PN,sb=SB,on=ON,bk=BK,e=WE if wire else None)
    if cloth: v,F,mm,of,_,fk_=clothes(); sn=smoothn(X,FQ,Nn,6); hid=np.isin(np.arange(NHI),v); C_=smoothp(X[v]+sn[v]*of[:,None],F,12); add(C_,F,mm,pn=smoothn(X[v],F,PN[v],2),sb=np.full(len(v),.5),on=sn[v])
    if head is not None: add(head[0],HF,HM+len(MATS),pn=head[1],sb=np.full(len(HP),.5))
    if HAIR and hair is not None and HR is not None: r_,t_=hair; hp_=HR['P']@r_.T+t_; q_=HR['P']-np.array([0,.005,1.44]); q_=q_/np.array([.165,.155,.19])**2; q_/=np.linalg.norm(q_,axis=1,keepdims=True); hn_=vnormals(hp_,np.where(HR['F']<0,HR['F'][:,:1],HR['F'])); add(hp_,HR['F'],np.where(HR['mat']==1,MATS.index('band'),MATS.index('hair')),pn=q_@r_.T,sb=np.full(len(hp_),.5),on=hn_)
    for P,F,mi in extra: F=np.asarray(F); add(np.asarray(P,float),F,np.full(len(F),mi),pn=vnormals(np.asarray(P,float),F),sb=np.full(len(P),.5),on=vnormals(np.asarray(P,float),F))
    np.savez(f,k=k,mats=np.array(MATS+HMN),**o)
def render(jobs,par=2):
    ps=[]; n=min(par,len(jobs)) or 1
    for i in range(n):
        q=jobs[i::n]; f=TT+'job%d_%d.json'%(os.getpid(),i); json.dump(q,open(f,'w',encoding='utf8'),ensure_ascii=False); ps.append((f,subprocess.Popen([BL,'-b','--factory-startup','--python-exit-code','1','--python',H+'/rend.py','--',f],stdout=subprocess.PIPE,stderr=subprocess.STDOUT)))
    for f,p in ps:
        out=p.communicate()[0].decode('utf8','ignore')
        if p.returncode: print(out[-1500:])
        os.remove(f)
def view(out,yaw,pit,c,w,h,pp): return dict(out=out,yaw=yaw,pit=pit,c=list(map(float,c)),w=w,h=h,pp=pp)
def sheet(rows,out,lab=None,bg=(40,40,42)):
    """rows: [[(图, 字)]]"""
    ims=[[(Image.open(f).convert('RGB') if isinstance(f,str) else f,t) for f,t in r] for r in rows]; W=max(sum(i.width for i,_ in r)+4*len(r) for r in ims); Hh=sum(max(i.height for i,_ in r)+4 for r in ims); S_=Image.new('RGB',(W,Hh),bg); d=ImageDraw.Draw(S_); y=0
    for r in ims:
        x=0
        for i,t in r:
            S_.paste(i,(x,y))
            if t: w=d.textlength(t,font=FO(16)); d.rectangle([x,y,x+w+10,y+23],fill=(20,20,20)); d.text((x+5,y+1),t,font=FO(16),fill=(255,230,80))
            x+=i.width+4
        y+=max(i.height for i,_ in r)+4
    S_.save(out); return S_
