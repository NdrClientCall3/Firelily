# 实测数字：权重、对称、截面面积、坐姿厚度、接缝、互穿。写 tmp/check.txt
from core import *; from model import Model; from poses import *; import poses; from scipy.spatial import cKDTree
out=[]; 
def say(*a): t=' '.join(str(x) for x in a); print(t); out.append(t)
M=Model(); mk=np.load(TP+'/rig.npz')['marks']; PIT,CRO,(xw,zw,ztop)=mk; WH=M.WH; mi=mirh(); sw=np.load(TP+'/w.npz')['sw']
E=np.unique(np.sort(np.concatenate([FQ[:,[0,1]],FQ[:,[1,2]],FQ[:,[2,3]],FQ[:,[3,0]]]),1),axis=0); arm=WH[:,[BI[b] for b in BN if b[-1]=='L' and (b[:4] in('uarm','farm','hand') or b[:3] in('ftw','ix1','ix2','ix3','md1','md2','md3','rg1','rg2','rg3','lt1','lt2','lt3','th1','th2','th3'))]].sum(1)>.5
def mat_sec(p,n,keep):
    """静止时在平面上切一圈，把这圈皮肤记住，弯了以后量它围的面积"""
    s=(HI0-p)@n; m=((s[E[:,0]]<0)!=(s[E[:,1]]<0))&keep[E].all(1); a,b=E[m].T; t=(s[a]/(s[a]-s[b]))[:,None]; q=HI0[a]*(1-t)+HI0[b]*t; c=q.mean(0); u=np.cross(n,[0,1,0] if abs(n[1])<.9 else [1,0,0]); u/=np.linalg.norm(u); v=np.cross(n,u); o=np.argsort(np.arctan2((q-c)@v,(q-c)@u)); return a[o],b[o],t[o]
def area(X,s): a,b,t=s; q=X[a]*(1-t)+X[b]*t; q=q-q.mean(0); return np.linalg.norm(np.cross(q,np.roll(q,-1,0)).sum(0))/2
def table(nm,secs,ps,lim=.12):
    A0_=[area(HI0,s) for _,s in secs]; worst=0; say('【%s】面积相对静止 %%  '%nm,'  '.join(p for p,_ in ps))
    for (t,s),a in zip(secs,A0_): r=[area(X,s)/a-1 for _,X in ps]; worst=max(worst,max(abs(x) for x in r)); say('  %-14s'%t,'  '.join('%+6.1f%s'%(x*100,'*' if abs(x)>lim else ' ') for x in r))
    say('  最大变化 %.1f%%'%(worst*100)); return worst
say('点',N,NHI,'每点最多',(WH>0).sum(1).max(),'根；左右差 %.1e'%np.abs(WH-WH[mi][:,sw]).max(),'形变',len(M.keys))
L=HI0[:,0]>-1e-9; legk=L&~arm; hip,kn,an=HD['thighL'],HD['shinL'],HD['footL']; Zp=np.array([0,0,1.]); hs=[(str(a),M.pose(both(leg(a,min(a,90))))[0]) for a in(30,60,90,110)]
table('大腿、胯',[('胯 z%.3f'%z,mat_sec(np.array([0,0,z]),Zp,legk)) for z in np.linspace(zw-.03,CRO[2]+.012,5)]+[('大腿 z%.3f'%z,mat_sec(np.array([0,0,z]),Zp,legk&(HI0[:,2]<CRO[2]))) for z in np.linspace(CRO[2]-.012,kn[2]+.07,5)],hs)
table('膝、小腿',[('z%.3f'%z,mat_sec(np.array([0,0,z]),Zp,legk&(HI0[:,2]<CRO[2]))) for z in np.linspace(kn[2]+.07,kn[2]-.12,8)],[(str(a),M.pose(leg(0,a))[0]) for a in(45,90,120)])
a=(TL['farmL']-HD['uarmL']); a/=np.linalg.norm(a); al=np.linalg.norm(HD['farmL']-HD['uarmL']); u1=UA; f1=FA
table('肘',[('%+d mm'%(d*1e3),mat_sec(HD['farmL']+(f1 if d>0 else u1)*d,(f1 if d>0 else u1),arm&L)) for d in(-.06,-.04,-.02,-.006,.006,.02,.04,.06)],[(str(k),M.pose({'farmL':rot(EL,k)})[0]) for k in(45,90,130)])
X=M.pose(both(leg(90,90)))[0]; m=L&~arm&(HI0[:,0]>.02); q=X[m]; und=q[(q[:,0]>.3*xw)&(q[:,0]<.85*xw)]; say('【坐姿】')
prof=[]
for y in np.linspace(hip[1]+.03,hip[1]-.55*np.linalg.norm(kn-hip),9): s=und[abs(und[:,1]-y)<.008]; prof.append((y,s[:,2].min() if len(s) else np.nan))
prof=np.array(prof); say('  髋关节到坐面 mm','%.1f'%((hip[2]-np.nanmin(prof[:,1]))*1e3),' 坐面从臀后到大腿中段的高低差 mm','%.1f'%((np.nanmax(prof[:,1])-np.nanmin(prof[:,1]))*1e3),np.round((hip[2]-prof[:,1])*1e3,1).tolist())
mid=lambda X_,b,t:X_[L&~arm&(abs((HI0-HD[b])@((TL[b]-HD[b])/np.linalg.norm(TL[b]-HD[b])**2)-t)<.03)]
fb_=(HI0[FQ][:,:,0]>-1e-6).all(1)&~arm[FQ].any(1)&(HI0[FQ][:,:,0]<.055).all(1); bk=X[FQ[fb_]]; bk=np.concatenate([sum(w_*bk[:,k_] for k_,w_ in enumerate((a_*b_,a_*(1-b_),(1-a_)*(1-b_),(1-a_)*b_))) for a_ in np.linspace(0,1,6) for b_ in np.linspace(0,1,6)]); say('  背线（z 相对髋关节, y）',[(round((z-hip[2])*1e3),round(float(bk[abs(bk[:,2]-z)<.008][:,1].max()*1e3),1)) for z in np.arange(hip[2]-.06,zw+.03,.03) if (abs(bk[:,2]-z)<.008).any()])
def inter(X_,A,Bm,nm):
    """A 里的点扎进 B 多深"""
    Nn=vnormals(X_); kt=cKDTree(X_[Bm]); d,i=kt.query(X_[A],k=4); s=((X_[A][:,None]-X_[Bm][i])*Nn[Bm][i]).sum(2).max(1); bad=s<-.0008; say('  互穿',nm,int(bad.sum()),'点','最深 mm %.1f'%(-s.min()*1e3 if bad.any() else 0))
T=L&(WH[:,BI['thighL']]>.9); BLY=(WH[:,BI['thighL']]<.1)&~arm&(HI0[:,2]<zw+.05)&(HI0[:,2]>CRO[2]); CF=L&(WH[:,BI['shinL']]>.95)
for n,p in(('坐',both(leg(90,90))),('蹲',both(leg(112,132,20)))): X_=M.pose(p)[0]; inter(X_,T,BLY,n+' 大腿对肚子'); inter(X_,CF,T,n+' 小腿对大腿')
hz=np.load(TP+'/head.npz'); from show import headw; HWt=headw(); w0=0
bd={}; 
for f in FQ:
    for a_,b_ in zip(f,np.roll(f,-1)): k=(min(a_,b_),max(a_,b_)); bd[k]=bd.get(k,0)+1
sv=np.load(TP+'/w.npz')['seamh']; hp=hz['P']; d,i=cKDTree(hp).query(HI0[sv])
for n in('静止','转头60','低头','抬臂前90','抬臂侧90','上举过头','弯腰','待机2 重心在左腿'): p=P[n]; X_=M.pose(p)[0]; Hh=lbs(hp,HWt,p); w0=max(w0,np.linalg.norm(X_[sv]-Hh[i],axis=1).max())
say('【脖子接缝】转头、低头、举手、弯腰等八个姿势 最大缝 mm %.3f'%(w0*1e3)); open(TP+'/check.txt','w',encoding='utf8').write('\n'.join(out))
