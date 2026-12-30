# 横截面：sect.slices(npz) → {名: Nx2 毫米点云线段}；按细分一档的整身切
import sys,numpy as np; sys.path.insert(0,'tools'); import cc
def body(npz,lv=1):
    d=np.load(npz,allow_pickle=True); X=d['P'].astype(float); F=[list(map(int,f)) for f in d['F']]; ix,sg,G,mp=cc.mirror(len(X),F,[i for i in range(len(X)) if abs(X[i,0])<1e-7]); Y=X[ix]; Y[:,0]*=np.where(sg==0,0,sg)
    for _ in range(lv): Y,G=cc.subdiv(G,Y)
    return Y,np.array(G)
def cut(Y,G,p,n,u,v,keep=None):
    """平面 (p,n) 切出线段，投到 u,v 轴，毫米"""
    h=(Y-p)@n; q=h[G]; S=[]
    for f in G[(q.min(1)<=0)&(q.max(1)>0)]:
        c=[]
        for a,b in zip(f,np.roll(f,-1)):
            if (h[a]<=0)!=(h[b]<=0): t=h[a]/(h[a]-h[b]); c.append(Y[a]+(Y[b]-Y[a])*t)
        if len(c)==2 and (keep is None or keep((c[0]+c[1])/2)): S.append([[(k-p)@u*1e3,(k-p)@v*1e3] for k in c])
    return np.array(S)
X_,Y_,Z_=np.eye(3); AX=np.array([.53,0,-.848]); AX/=np.linalg.norm(AX); AU=np.array([.848,0,.53]); AU/=np.linalg.norm(AU)
def slices(npz):
    Y,G=body(npz); r={}
    for z in(1.16,1.08,1.00,.95,.86,.76): r['z %.2f'%z]=cut(Y,G,np.array([0,0,z]),Z_,X_,Y_,lambda c:abs(c[0])<(.13 if z<1.1 else .2))
    for n,z in(('大腿 .64',.64),('大腿 .56',.56),('小腿 .36',.36),('小腿 .22',.22)): r[n]=cut(Y,G,np.array([.06,0,z]),Z_,X_,Y_,lambda c:c[0]>0)
    for n,s in(('上臂',.13),('前臂',.32)): r[n]=cut(Y,G,np.array([.109,-.004-(.02 if s>.3 else 0),1.183])+AX*s,AX,AU,Y_,lambda c:c[0]>.13)
    return r,Y,G
if __name__=='__main__':
    r,Y,G=slices(sys.argv[1])
    for k,s in r.items(): p=s.reshape(-1,2); w,h=np.ptp(p[:,0]),np.ptp(p[:,1]); o=p-(p.max(0)+p.min(0))/2; print(k,'宽 %.0f 厚 %.0f'%(w,h),'方圆度(对角半径/椭圆=1) %.3f'%np.median([np.hypot(a/(w/2),b/(h/2)) for a,b in o if abs(abs(a)/(w/2)-abs(b)/(h/2))<.12]))
