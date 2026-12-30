# 低面 + 细分一档的正式版数据 -> tmp/final.npz
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H+'/tools')
import numpy as np, cc, json
from pose import R,BN; import corrective as C
D=C.build(); K=list(D); F=[list(map(int,f)) for f in R['F']]; P=R['P']; n=len(P); pf=R['part']; W=R['W']
def ppart(F,pf,n):                                              # 点的分区：衣服优先，10 让给 9，其余取小；隐藏时“任一顶点在隐藏区”的面不画
    o=np.full(n,99); rk={1:0,2:1,9:2,3:3,4:4,5:5,6:6,7:7,8:8,10:9}
    for f,p in zip(F,pf):
        for v in f:
            if o[v]==99 or rk[int(p)]<rk[int(o[v])]: o[v]=p
    return o
S=np.c_[P,W,np.concatenate([D[k] for k in K],1),R['TK'],R['SB'],R['BK']]; X1,F1=cc.subdiv(F,S); X2,F2=cc.subdiv(F1,X1[:,:3])
def vn(X,F,m):
    F=np.array(F); nn=np.cross(X[F[:,2]]-X[F[:,0]],X[F[:,3]]-X[F[:,1]]); o=np.zeros_like(X); [np.add.at(o,F[:,k],nn) for k in range(4)]; o/=np.linalg.norm(o,axis=1,keepdims=True)+1e-12; return o[:m]
N1=vn(X2,F2,len(X1)); N0=N1[:n]
# ---------- 代理法线 _PN：手臂、腿用绕中线的圆柱法线，袖子绕袖中线，躯干和手脚用抹平的法线 ----------
def proxy(X,F,N,pp,IN,W,scale):
    from scipy.sparse import coo_matrix; F=np.array(F); n=len(X); a=np.r_[F.ravel(),np.roll(F,-1,1).ravel()]; b=np.r_[np.roll(F,-1,1).ravel(),F.ravel()]; ok=(IN[a]<.5)&(IN[b]<.5); A=coo_matrix((np.ones(ok.sum()),(a[ok],b[ok])),(n,n)).tocsr(); A.data[:]=1; dg=np.maximum(np.asarray(A.sum(1)).ravel(),1); A=A.multiply(1/dg[:,None]).tocsr(); has=(A.getnnz(1)>0)
    nz=lambda v:v/(np.linalg.norm(v,axis=1,keepdims=True)+1e-12)
    def sm(N,m,k):
        N=N.copy(); m=m&has&(IN<.5)
        for _ in range(int(k*scale)): N[m]=nz(.5*N+.5*(A@N))[m]
        return N
    def radial(P,C):                                        # 到折线中线的垂直方向
        C=np.array(C); best=np.full(len(P),9.); o=np.zeros_like(P); t_=[(b_-a_)/np.linalg.norm(b_-a_) for a_,b_ in zip(C,C[1:])]
        S_=np.r_[0,np.cumsum([np.linalg.norm(b_-a_) for a_,b_ in zip(C,C[1:])])]; from scipy.ndimage import gaussian_filter1d as g1
        u=np.linspace(0,S_[-1],80); D_=np.stack([g1(np.interp(u,S_,C[:,k]),4,mode='nearest') for k in range(3)],1); T_=nz(np.gradient(D_,axis=0)); i=((P[:,None]-D_[None])**2).sum(-1).argmin(1); d=P-D_[i]; d-=(d*T_[i]).sum(1,keepdims=True)*T_[i]; return nz(d)
    mi=np.array([-1,1,1.]); side=X[:,0]<0; Y=np.where(side[:,None],X*mi,X); O=N.copy(); hd=R['hand']; wb=lambda *b:sum(W[:,BN.index(x+'L')]+W[:,BN.index(x+'R')] for x in b)
    tor=np.isin(pp,(1,2)); O=sm(O,tor,70); O=sm(O,np.isin(pp,(9,10)),10); O=sm(O,pp==5,5); O=sm(O,pp==8,7)
    for C,m,w in((R['CLA'],np.isin(pp,(3,4)),.92),(R['CLL'],np.isin(pp,(6,7)),.92)):
        r_=radial(Y[m],C); r_=np.where(side[m][:,None],r_*mi,r_); O[m]=nz(r_*w+N[m]*(1-w))
    m=(pp==1)&(IN<.5); u=np.clip((wb('uarm')-.55)/.4,0,1)[m][:,None]; r_=radial(Y[m],R['CLS']); r_=np.where(side[m][:,None],r_*mi,r_); O[m]=nz(O[m]*(1-u)+r_*u)
    O=sm(O,pp==1,8); O=sm(O,np.isin(pp,(3,4,5,6,7,8))&((np.abs(Y-hd[0])**2).sum(1)**.5<.035),5); O=sm(O,np.isin(pp,(7,8))&(np.abs(X[:,2]-.105)<.022),7); return O
def lim(W):
    W=np.where(W<1e-3,0,W); i=np.argsort(-W,1)[:,4:]; np.put_along_axis(W,i,0,1); return W/W.sum(1,keepdims=True)
nb=len(BN); a=3+nb; IN0=R['IN']; IN1=cc.subdiv(F,IN0[:,None].astype(float))[0][:,0]; q0=ppart(F,pf,n); q1=ppart(F1,np.repeat(pf,4),len(X1)); PN0=proxy(P,F,N0,q0,IN0,W,1); PN1=proxy(X1[:,:3],F1,N1,q1,IN1,X1[:,3:a],2.6); o=dict(PN0=PN0,PN1=PN1,P0=P,F0=np.array(F),pf0=pf,mf0=R['mat'],W0=W,pp0=ppart(F,pf,n),ON0=N0*R['TK'][:,None],SB0=R['SB'],BK0=R['BK'],
 P1=X1[:,:3],F1=np.array(F1),pf1=np.repeat(pf,4),mf1=np.repeat(R['mat'],4),W1=lim(X1[:,3:a]),pp1=ppart(F1,np.repeat(pf,4),len(X1)),SB1=X1[:,-2],BK1=X1[:,-1],ON1=N1*np.clip(X1[:,-3],0,None)[:,None],keys=np.array(K),bones=R['bones'],parent=R['parent'],head=R['head'],tail=R['tail'])
for i,k in enumerate(K): o['K0_'+k]=D[k]; o['K1_'+k]=X1[:,a+3*i:a+3*i+3]
np.savez(H+'/tmp/final.npz',**o); print('低面',len(F),'正式版',len(F1),'点',len(X1),'键',K,{k:round(float(np.abs(v).max()*1e3),1) for k,v in D.items()})
print({int(p):int((pf==p).sum()) for p in np.unique(pf)})

# ---------- 膝后两笔短线 ----------
X=X2; seg=(np.abs(X[:,2]-.462)<.05)&(X[:,0]>.01)&(X[:,1]>-.06)&np.isin(np.r_[q1,np.full(len(X2)-len(q1),6)],(6,7)); L=X[seg]; L=L[(L[:,2]>.42)&(L[:,2]<.50)]; from scipy.spatial import cKDTree; T1=cKDTree(X1[:,:3]); W1=o['W1']
cl=lambda z:np.array([np.interp(z,R['CLL'][::-1,2],R['CLL'][::-1,k]) for k in(0,1)])
V=[];Fk=[];Wk=[]
for sg in(1,-1):
    for a0,z0,z1,tl in((-.47,.4765,.4600,.05),(.43,.4735,.4585,-.06)):      # 绕正后方的角、上端、下端、斜
        b=len(V)
        for i,u in enumerate(np.linspace(0,1,6)):
            z=z0+(z1-z0)*u; an=a0+tl*(u-.5); c=cl(z); wd=.0011*np.sin(np.pi*min(1,.12+.88*(1-u)**.8))**.8*(1 if 0<i<5 else .15)
            for x in(-1,0,1):
                th=an+x*wd/.042; dr=np.array([np.sin(th),np.cos(th)]); q_=L[np.abs(L[:,2]-z)<.0045]; d2=q_[:,:2]-c; t2=np.arctan2(d2[:,0],d2[:,1]); j=np.argsort(np.abs(t2-th))[:6]; r_=np.average(np.hypot(d2[j,0],d2[j,1]),weights=1/(np.abs(t2[j]-th)+.02)); p=np.r_[c+dr*(r_+.0007),z]; w=W1[T1.query(p)[1]]; p=p*[sg,1,1]
                if sg<0: w=w[[BN.index(x_[:-1]+{'L':'R','R':'L'}[x_[-1]]) if x_[-1] in'LR' else k for k,x_ in enumerate(BN)]]
                V.append(p); Wk.append(w)
        for i in range(5):
            for x in(0,1): f4=[b+i*3+x,b+i*3+x+1,b+i*3+x+4,b+i*3+x+3]; Fk.append(f4 if sg<0 else f4[::-1])
V=np.array(V); nn=np.cross(V[Fk[0][2]]-V[Fk[0][0]],V[Fk[0][3]]-V[Fk[0][1]]); Fk=np.array(Fk)
if nn[1]<0: Fk=Fk[:,::-1]
o.update(Pk=V,Fk=Fk,Wk=np.array(Wk)); np.savez(H+'/tmp/final.npz',**o); C.write_json(H+'/correctives.json'); print('膝后线',len(V),len(Fk))
