# 只跑过一次：把定好的手指权重和关节搬到 body3/输入/手和脚.blend 那只手（同名点，局部刚体对位）。结果 手脚库.npz，新网格靠它。以后不用再跑
import numpy as np
L=dict(np.load('G:/Firelily_game/model3d/body2/bind/手脚库.npz')); a=np.load('tmp/hand_in.npz'); d={str(n):p for n,p in zip(a['n'],a['P'])}; nm=[str(x) for x in L['hname']]; Q=np.array([d[n] for n in nm]); P=L['hP']; un=lambda v:v/np.linalg.norm(v)
def kab(A,B,w):
    w=w/w.sum(); ca,cb=w@A,w@B; U,S,V=np.linalg.svd((A-ca).T@((B-cb)*w[:,None])); D=np.diag([1,1,np.sign(np.linalg.det(V.T@U.T))]); R=V.T@D@U.T; return R,cb-R@ca
def loc(p,s=.009): return kab(P,Q,np.exp(-((P-p)**2).sum(1)/2/s**2)+1e-9)
mv=lambda p,s=.009:(lambda r:r[0]@p+r[1])(loc(p,s)); out=dict(L); out['hP']=Q; out['jh']=np.array([mv(p,.016 if str(b)=='handL' else .009) for b,p in zip(L['jB'],L['jh'])]); out['jt']=np.array([mv(p,.016 if str(b)=='handL' else .009) for b,p in zip(L['jB'],L['jt'])])
J={str(b):p for b,p in zip(L['jB'],L['jh'])}; T={str(b):p for b,p in zip(L['jB'],L['jt'])}; out['axv']=np.array([loc((J[str(b)]+T[str(b)])/2)[0]@v for b,v in zip(L['axn'],L['axv'])]); jn={str(b):p for b,p in zip(out['jB'],out['jh'])}
Rp=loc((J['handL']+J['md1L'])/2,.03)[0]; al=un(jn['md1L']-jn['handL']); bk=Rp@L['back']; bk=un(bk-al*(bk@al)); th=np.cross(al,bk); th*=np.sign(th@(Rp@L['thumb'])); out.update(along=al,back=bk,thumb=th); np.savez('手脚库.npz',**{k:v for k,v in out.items() if k[0]!='f' and k not in('hidx','ankle','ball','toe')}); print('指根位移后各节长 mm',{f:[round(np.linalg.norm(dict(zip(map(str,out['jB']),out['jt']))[f+'%dL'%k]-jn[f+'%dL'%k])*1e3,1) for k in(1,2,3)] for f in('ix','md','rg','lt','th')})
