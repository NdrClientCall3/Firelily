# 安全裤：和裙子绑成一套，穿裙子就一定有它。平角、合身，裤口比裙摆短约 8 厘米；裆比裤口低时裤口自动放到裆下 2.5 厘米。
# 用短裤那套裁片（前后左右四片）收到身体上，只留 3 毫米。-- 输出名
import sys; sys.path.insert(0,'G:/Firelily_game/model3d/clothes/tools'); from lib import *; import shorts as st, fit
n=args()[0]; GAP=.0030; clear(); d=np.load(BD+'body.npz'); old=(d['part']==1).any(); GAP=.0012 if old else GAP       # 旧素体自带短裤壳，图里会隐藏，新的贴着它做
cd=np.load(BD+'col_all.npz'); k_=np.abs(cd['P'][:,0]); T=tree(mesh('实心',cd['P'],cd['F']))
zc=st.crotch(); hem=min(fit.REF['skirt_z']+.080,zc-.025); P=st.auto(WE=GAP,HE=0,ARC=0,HEM=hem,TOP=.944,GAP=GAP+.002,DROP=.004,EASE=.985); w,f,bk=fit.sec(P['TOP'])
t=st.thigh(hem+.01); P['leg']=np.array((max(t[0],t[2]+GAP+.0015),t[1],t[2]+GAP+.001,t[3]+GAP+.001)); t2=st.thigh(max(zc-.012,hem+.012)); P['leg0']=np.array((max(t2[0],t2[2]+GAP+.0015),t2[1],t2[2]+GAP+.001,t2[3]+GAP+.001)); P['waist']=(w+GAP,P['yc']-(f-GAP),bk+GAP-P['yc'])
V,F,S,ID,W=st.build(P); Z0=W[:,2].copy(); low=np.zeros(len(W),bool)
for k_ in ID: low[ID[k_][:P['NL']+1].ravel()]=True        # 裆以下每一圈保持水平，裤口平齐
pin=st.pins(P,ID)
W=st.legs(P,W,ID,Z0,GAP)
for it in range(4):                                         # 贴身：直接收到身体外 GAP，再抹平，不起褶
    W=pushout(T,W,list(ID.values()),GAP+.0006,it=6,keep=np.where(low)[0],sew=S); D,N=sdist(T,W); k=D>GAP+.003; k&=(W[:,2]>zc+.02); k&=(D<.05); W[k]-=N[k]*((D[k]-GAP-.002)*.6)[:,None]
rt=merge_map(S,len(W)); cnt=np.bincount(rt,minlength=len(W)); X=np.stack([np.bincount(rt,W[:,k],len(W)) for k in range(3)],1)/np.maximum(cnt,1)[:,None]; F2=np.array([f_ for f_ in rt[F] if len(set(f_))==4]); u=np.unique(F2); mp=np.full(len(X),-1); mp[u]=np.arange(len(u)); X=X[u]; F2=mp[F2]; M=len(X); zl=np.full(M,np.nan); zl[mp[rt[np.where(low)[0]]]]=Z0[low]; lw=~np.isnan(zl); Xl=X[lw].copy()
E=np.sort(np.r_[F2[:,[0,1]],F2[:,[1,2]],F2[:,[2,3]],F2[:,[3,0]]],1); E,c_=np.unique(E,axis=0,return_counts=True); bd=np.zeros(M,bool); bd[E[c_==1]]=True; A,B=E.T; dg=np.bincount(A,minlength=M)+np.bincount(B,minlength=M)
for it in range(30): m_=np.stack([np.bincount(A,X[B,j],M)+np.bincount(B,X[A,j],M) for j in range(3)],1)/dg[:,None]; fr=~bd&~lw; X[fr]+=(m_-X)[fr]*.4; D,N=sdist(T,X); k=D<GAP; k&=~lw; X[k]+=N[k]*(GAP-D[k])[:,None]
hz=X[mp[rt[np.r_[ID['FL'][0],ID['BL'][0]]]]]; Tr=tree(body((3,4,5))); D=np.abs(sdist(Tr,X)[0]); np.savez(R+f'tmp/{n}_m.npz',P=X,F=F2,**{'g_'+k_:mp[rt[ID[k_]]] for k_ in ID}); print('安全裤：裆 %.3f 裤口 %.3f（裙摆 %.3f） 离身体 %.1f–%.1f mm 面 %d'%(zc,hem,fit.REF['skirt_z'],D.min()*1e3,np.percentile(D,99)*1e3,len(F2)))
