# 成品的算法版：摆姿势 = 修正形变 + 线性蒙皮（和网页一致）
from core import *
class Model:
    def __init__(s,corr=True):
        s.WH=np.load(TP+'/w.npz')['WH']; s.keys={}; s.K={}
        if corr and os.path.exists(TP+'/k.npz'): z=np.load(TP+'/k.npz'); s.K={str(n):k for n,k in zip(z['names'],z['KH'].astype(float))}; s.keys=json.load(open(OD+'/correctives.json',encoding='utf8'))['keys']
        s.N0=vnormals(HI0); a=TP+'/a.npz'; s.A=dict(np.load(a)) if os.path.exists(a) else {}
    def offs(s,p):
        d=np.zeros((NHI,3)); 
        for k,v in drive(s.keys,p).items():
            if abs(v)>1e-6: d+=v*s.K[k]
        return d
    def pose(s,p,move=(0,0,0)):
        X=lbs(HI0,s.WH,p,move,s.offs(p)); Rm,tm=fk(p,move); A,_=blend(s.WH,Rm,tm); nr=lambda q:(lambda n:n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9))(np.einsum('vij,vj->vi',A,q)); on=s.A.get('ON',s.N0); w=np.linalg.norm(on,axis=1,keepdims=True); return X,nr(s.A.get('PN',s.N0)),nr(on)*w
