# 轮廓 -> 各高度的边（米）。leg(z): 内x,外x,前y,后y ; arm(): 中线、半宽
import numpy as np, os
from scipy.ndimage import gaussian_filter1d as g1
K=503.75; D=os.path.dirname(os.path.abspath(__file__))+'/../tmp/'
s=np.load(D+'sil.npz')['s']; Z=lambda y:(868-y-.5)/K
def runs(r,off=0):
    d=np.diff(np.r_[0,r.astype(int),0]); return [(a+off-.5,b+off-.5) for a,b in zip(np.where(d==1)[0],np.where(d==-1)[0]) if b-a>4]
def leg_table():
    T=[]
    for y in range(549,822):
        f=runs(s[y,:420]); b=runs(s[y,1190:],1190); q=runs(s[y,860:1120],860)
        f=[r for r in f if r[1]-r[0]>18]; b=[r for r in b if r[1]-r[0]>18]
        i=[];o=[]
        for (l,r),ax in((f[-2:],221.-.3),(b[-2:],1378.7)): i+=[ax-l[1],r[0]-ax]; o+=[ax-l[0],r[1]-ax]
        T.append((Z(y),np.mean(i)/K,np.mean(o)/K,(q[0][0]-1011.5)/K,(q[-1][1]-1011.5)/K))
    T=np.array(T); T[:,1:]=g1(T[:,1:],3,axis=0,mode='nearest'); return T[::-1]
def arm_table():
    T=[]
    for y in range(341,449):
        f=runs(s[y,:420]); b=runs(s[y,1190:],1190); i=[];o=[]
        for (l,r),ax in(((f[0],f[-1]),220.7),((b[0],b[-1]),1378.7)): i+=[ax-l[1],r[0]-ax]; o+=[ax-l[0],r[1]-ax]
        T.append((Z(y),np.mean(i)/K,np.mean(o)/K))
    T=np.array(T); T[:,1:]=g1(T[:,1:],3,axis=0,mode='nearest'); return T
def arm_axis():
    """返回 沿轴弧长 t, 中心(x,z), 单位方向(x,z), 半宽（垂直于轴）"""
    T=arm_table(); O=T[:,[2,0]]; I=T[:,[1,0]]; c=(O+I)/2
    def hit(P,p,u):
        # 折线 P 与直线 p+u*t 的交点，两端外推
        P=np.r_[[P[0]+(P[0]-P[12])*2.5],P,[P[-1]+(P[-1]-P[-9])*2.5]]
        n=np.array([-u[1],u[0]]); d=(P-p)@n; k=np.where(d[:-1]*d[1:]<=0)[0]
        if not len(k): return None
        t=[(P[j]+(P[j+1]-P[j])*d[j]/(d[j]-d[j+1]+1e-12)-p)@u for j in k]; return min(t,key=abs)
    for _ in range(12):
        c[:,0]=g1(c[:,0],5,mode='nearest') if _<2 else c[:,0]; d=np.gradient(c,axis=0); d=g1(d,6,axis=0,mode='nearest'); d/=np.linalg.norm(d,axis=1,keepdims=True)
        w=[];c2=[]
        for p,q in zip(c,d):
            u=np.array([-q[1],q[0]]); a,b=hit(O,p,u),hit(I,p,u); w.append((a-b)/2); c2.append(p+u*(a+b)/2)
        c=np.array(c2); w=np.array(w)
    t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]; return t,c,d,w
if __name__=='__main__':
    L=leg_table(); print(L[::14].round(4)); t,c,d,w=arm_axis(); print(np.c_[t,c,d,w][::6].round(4))
