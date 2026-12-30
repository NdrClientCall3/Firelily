# 收尾（教程 A6）：合并缝口、磨掉缝口硬折和袖口锯齿、压掉细皱留大褶、把离身体不足 6 毫米的地方推开。-- 上衣模拟名 [键=值]
import sys; sys.path.insert(0,'G:/Firelily_game/model3d/clothes/tools'); from lib import *; import pattern as pt
a=args(); n=a[0]; K=dict(arm=110,fine=1,seam=6,cuff=40,gap=.0064)
for s in a[1:]: k,v=s.split('='); K[k]=float(v)
clear(); d=np.load(R+f'tmp/{n}.npz'); S=d['S']; X=d['P'].copy(); N=len(X); rt=merge_map(S,N); cnt=np.bincount(rt,minlength=N); X=np.stack([np.bincount(rt,X[:,k],N) for k in range(3)],1)/np.maximum(cnt,1)[:,None]
F=np.array([f for f in rt[d['F']] if len(set(f))==4]); u=np.unique(F); mp=np.full(N,-1); mp[u]=np.arange(len(u)); X=X[u]; F=mp[F]; M=len(X)
E=np.sort(np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,3]],F[:,[3,0]]],1); E,c=np.unique(E,axis=0,return_counts=True); be=E[c==1]; A,B=E.T; deg=np.bincount(A,minlength=M)+np.bincount(B,minlength=M)
um=lambda Y:np.stack([np.bincount(A,Y[B,j],M)+np.bincount(B,Y[A,j],M) for j in range(3)],1)/deg[:,None]-Y
bd=np.zeros(M,bool); bd[be]=True; bdeg=np.bincount(be[:,0],minlength=M)+np.bincount(be[:,1],minlength=M)
ub=lambda Y:np.where(bd[:,None],np.stack([np.bincount(be[:,0],Y[be[:,1],j],M)+np.bincount(be[:,1],Y[be[:,0],j],M) for j in range(3)],1)/np.maximum(bdeg,1)[:,None]-Y,0)
# 离缝口的圈数
def rings(seed,k):
    r=np.full(M,99); r[seed]=0
    for i in range(1,k+1): m=r==i-1; q=np.r_[B[m[A]],A[m[B]]]; q=q[r[q]==99]; r[q]=i
    return r
arm=[]; idF=d['id_F']; nd=int(d['nd'])
for k in('id_SFL','id_SBL','id_SFR','id_SBR'): arm+=[mp[rt[d[k][:,0]]]]; 
ot=[mp[rt[d['id_'+k][e]]] for k in('SFL','SFR') for e in(0,-1)]+[mp[rt[idF[:nd+1,e]]] for e in(0,-1)]
rs=rings(np.unique(np.concatenate(arm+ot)),5); ws=np.clip(1-rs/3,0,1)*.5
cu=np.unique(np.concatenate([mp[rt[d[k][:,-1]]] for k in('id_SFL','id_SBL','id_SFR','id_SBR')])); wc=np.clip(1-rings(cu,5)/5,0,1)
T1=tree(mesh('c',*(lambda q:(q['P'],q['F']))(np.load(BD+'col_top.npz')))); T2=tree(body((1,5,8),name='露出'))
sp=R+f"tmp/{n.replace('tee','shorts')}"; T3=None
if pt.STYLE=='tee' and pt.N_ and os.path.exists(sp+'_m.npz'): q_,r_=np.load(sp+'_m.npz'),np.load(sp+'_band.npz'); T3=(mesh('裤',q_['P'],q_['F']),mesh('裤腰',r_['P'],r_['F'])); T3=[tree(t_) for t_ in T3]
def clear6(X,gap):
    if T3:                                                       # 短袖在短裤外面至少 2.5 毫米：沿离开身体中线的方向推
        for t_ in T3:
            for i in range(M):
                q=Vector(X[i]); c_,_,_,dd=t_.find_nearest(q,.02)
                if c_ is None or abs(c_.z-q.z)>.6*dd+1e-4: continue                  # 最近点在边沿上（布比裤腰还高）的不算
                o_=Vector((q.x,q.y-float(pt.PRM['YC']),0)).normalized(); s_=dd if (q-c_).dot(o_)>0 else -dd
                if s_<.0025: X[i]+=np.array(o_)*(.0025-s_)
    D,Nm=sdist(T1,X); m=D<gap; X[m]+=Nm[m]*(gap-D[m])[:,None]
    for i in range(M):
        q=Vector(X[i]); c_,nn,_,dd=T2.find_nearest(q)
        if dd<gap:
            v=q-c_; v=v if v.dot(nn)>0 else nn*gap; v=np.array(v.normalized()); X[i]=np.array(c_)+v*gap
    return X
neck=np.unique(mp[rt[np.r_[d['id_F'][-1],d['id_B'][-1]]]]); hold=X.copy()
for it in range(int(K['seam'])):                                   # 缝口附近：普通平滑，折痕化开
    l=um(X); l[bd]=ub(X)[bd]; X+=l*ws[:,None]
# 袖窿：沿缝的方向一条条理顺，折痕保留、锯齿去掉
gi={k:mp[rt[d['id_'+k]]] for k in('F','B','SFL','SBL','SFR','SBR')}; lines=[]
for k in('F','B'):
    for c_ in range(5): lines+=[(gi[k][nd-3:,c_],1-c_/5),(gi[k][nd-3:,-1-c_],1-c_/5)]
for k in('SFL','SBL','SFR','SBR'):
    for c_ in range(1,6): lines.append((gi[k][:,c_],1-c_/6))
for it in range(int(K['arm'])):
    dX=np.zeros_like(X); nW=np.zeros(M)
    for ln,w_ in lines: q=X[ln]; g=.5*(q[2:]+q[:-2])-q[1:-1]; np.add.at(dX,ln[1:-1],g*w_*.6); np.add.at(nW,ln[1:-1],1)
    X+=dX/np.maximum(nW,1)[:,None]
for it in range(int(K['cuff'])): l=ub(X); l2=ub(l); X-=l2*(wc>.95)[:,None]*.45; l=um(X); l2=um(l); l2[bd]=0; X-=l2*(wc*.45)[:,None]
if pt.STYLE=='tee' and pt.N_:                                    # 袖口沿着胳膊方向抹平，不出尖角
    P0_=pt.auto()
    for sg,ks in((1,('SFL','SBL')),(-1,('SFR','SBR'))):
        c_=np.unique(np.concatenate([gi[k][:,-1] for k in ks])); a_=P0_['AD']*(sg,1,1)
        for it in range(60): X[c_]+=((ub(X)[c_]@a_)[:,None]*a_)*.5
if pt.STYLE=='tee' and pt.N_:                                    # 领口一圈抹成顺的弧，附近几排跟着理顺
    f_,b_=mp[rt[d['id_F'][-1]]],mp[rt[d['id_B'][-1]]]; n_=(len(f_)-1)//2; lp=np.r_[f_[n_-14:n_+15],b_[n_-13:n_+14][::-1]]; wn=np.clip(1-rings(lp,5)/5,0,1); fz=np.zeros(M,bool); fz[lp]=True
    for it in range(14): Y=X[lp]; X[lp]=.5*Y+.25*(np.roll(Y,1,0)+np.roll(Y,-1,0))
    for it in range(12): l=um(X); l[bd]=0; X+=l*(wn*.5)[:,None]*(~fz)[:,None]
for it in range(int(K['fine'])):                                 # 双拉普拉斯：只去细皱
    l=um(X); l2=um(l); l2[bd]=0; X-=l2*.45
for it in range(5):
    X=clear6(X,K['gap']); 
    if it<4: l=um(X); l[bd]=ub(X)[bd]*.5; X+=l*.12
reg=np.zeros(M); al=np.zeros(M)                                   # 分区：0 衣身 1/-1 左右袖；al 从袖窿 0 到袖口 1
for k,sg in(('SFL',1),('SBL',1),('SFR',-1),('SBR',-1)):
    g_=gi[k]; reg[g_[:,1:].ravel()]=sg; al[g_.ravel()]=np.tile(np.linspace(0,1,g_.shape[1]),g_.shape[0])
P_=pt.auto(); import json; np.savez(R+f'tmp/{n}_m.npz',fold=json.dumps(pt.tee_folds(P_)),P=X,F=F,reg=reg,al=al,A0=P_['A0'],AD=P_['AD'],under=X[gi['SFL'][0]],hemF=X[gi['F'][0]],hemB=X[gi['B'][0]],**{'g_'+k_:v_ for k_,v_ in gi.items()}); D,_=sdist(T1,X); q=np.array([T2.find_nearest(Vector(x))[3] for x in X]); print('收尾：离碰撞体最小 %.1f mm，离露出的皮肤最小 %.1f mm'%(D.min()*1e3,q.min()*1e3),'下摆 z',X[mp[rt[idF[0]]],2].min().round(3))
# 白短袖的领口罗纹：沿领口一圈 12 毫米宽的窄条，微微往里收
import os
if os.environ.get('CL_STYLE')=='tee':
    f,b=mp[rt[d['id_F'][-1]]],mp[rt[d['id_B'][-1]]]; n=(len(f)-1)//2; nn=14; rg=np.r_[f[n-nn:n+nn+1],b[n-nn+1:n+nn][::-1]]; C=X[rg]; c=np.array((0,-.012,0)); o_=C-c; o_[:,2]=0; o_/=np.linalg.norm(o_,axis=1)[:,None]
    for _ in range(6): C=.5*C+.25*(np.roll(C,1,0)+np.roll(C,-1,0))
    if pt.N_:
        f2,b2=mp[rt[d['id_F'][-3]]],mp[rt[d['id_B'][-3]]]; rg2=np.r_[f2[n-nn:n+nn+1],b2[n-nn+1:n+nn][::-1]]; C2=X[rg2]
        for _ in range(8): C2=.5*C2+.25*(np.roll(C2,1,0)+np.roll(C2,-1,0))
        tv=C-C2
        for _ in range(8): tv=.5*tv+.25*(np.roll(tv,1,0)+np.roll(tv,-1,0))
        tv/=np.linalg.norm(tv,axis=1)[:,None]; rn=np.roll(C,-1,0)-np.roll(C,1,0); nv=np.cross(rn,tv); nv/=np.linalg.norm(nv,axis=1)[:,None]; nv*=np.sign((nv*(o_+np.array((0,0,.6)))).sum(1))[:,None]
        RB=np.array([C+tv*h+nv*a for a,h in((.0006,-.0050),(.0017,-.0040),(.0019,.0020),(.0015,.0085),(.0002,.0100),(-.0012,.0085),(-.0014,.0020))])
    else:
        pr=[(.0012,-.0040),(.0022,-.0020),(.0016,.0030),(-.0012,.0068),(-.0030,.0074),(-.0034,.0040)]; RB=np.array([C+o_*a+np.array((0,0,1.))*z for a,z in pr])
    if pt.N_:                                                      # 罗纹贴着脖子根：里沿离身体 2 毫米
        for it in range(6):
            for k_,g_ in enumerate((None,.0082,.0084,.0062,.0044,.0028,.0045)):
                if g_ is None: continue
                D_,N__=sdist(T1,RB[k_]); w_=np.where(D_>g_,.6,1.); mv=-N__*((D_-g_)*w_)[:,None]; mv=.5*mv+.25*(np.roll(mv,1,0)+np.roll(mv,-1,0)); RB[k_]+=mv
    I=np.arange(RB.shape[0]*len(rg)).reshape(-1,len(rg)); J=np.roll(I,-1,1); np.savez(R+f'tmp/{n_}_rib.npz' if 0 else R+f'tmp/{a[0]}_rib.npz',P=RB.reshape(-1,3),F=np.stack([I[:-1],J[:-1],J[1:],I[1:]],-1).reshape(-1,4))
