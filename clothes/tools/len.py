import numpy as np; d=np.load('../tmp/col_top.npz'); P=d['P']
from scipy.spatial import ConvexHull
def path(x,front,z0=.953,gap=.007):
    s=P[np.abs(np.abs(P[:,0])-x)<.004][:,1:]; s=s[(s[:,1]>.9)&(s[:,1]<1.285)] ; s=s*1; 
    yt=s[s[:,1]>s[:,1].max()-.004][:,0].mean(); q=s[(s[:,0]<yt) if front else (s[:,0]>yt)]
    # 从肩顶挂下来的绷紧线：外凸包
    h=q[ConvexHull(q).vertices]; top=h[h[:,1].argmax()]; ex=h[(-h[:,0] if front else h[:,0]).argmax()]
    a=h[(h[:,1]>=ex[1])]; a=a[np.argsort(-a[:,1])]; L=np.linalg.norm(np.diff(a,axis=0),axis=1).sum(); return top, ex, L+(ex[1]-z0)+gap*1.2
for x in(.05,.07,.09,.11,.13): print(x,[tuple(np.round(np.r_[r[0],r[1],r[2]],3)) for r in(path(x,1),path(x,0))])
for z in(1.27,1.25,1.23,1.2,1.18,1.154,1.12): 
  s=P[(np.abs(P[:,2]-z)<.004)&(np.abs(P[:,0])<.01)]; print(z,s[:,1].min().round(3),s[:,1].max().round(3))
s=P[(np.abs(P[:,1]+.005)<.008)&(P[:,2]>1.2)]; 
for x in(.045,.05,.055,.06,.07,.09,.11,.13): q=s[np.abs(s[:,0]-x)<.004]; print('肩顶',x,q[:,2].max().round(3) if len(q) else None)
