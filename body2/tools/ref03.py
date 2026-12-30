# 原图 03 的宽度（毫米）：放大图 tmp/o3c.png，头顶 y=30、鞋底 y=1168 对应 1.60 米。腿按皮肤色逐行量，手臂按垂直于中线量
import numpy as np
from PIL import Image
from scipy import ndimage as nd
MM=1600/1138.; Y=lambda z:int(round(1168-z*1000/MM)); Zf=lambda y:(1168-y)*MM/1000
A=np.asarray(Image.open('tmp/o3c.png').convert('RGB')).astype(float)
def skin(a): r,g,b=a[...,0],a[...,1],a[...,2]; return (r>215)&(g>150)&(b>130)&(r-b>18)&(r-b<95)&(r-g>8)
def runs(r,m=6): d=np.diff(np.r_[0,r.astype(int),0]); return [(a,b) for a,b in zip(np.where(d==1)[0],np.where(d==-1)[0]) if b-a>=m]
def armwidth(mask,p0,p1,n=12):
    """沿 p0→p1 的大致中线，逐点求垂直宽度；返回 (分数, 宽 px, 中心)"""
    p0,p1=np.array(p0,float),np.array(p1,float); o=[]
    c=[p0+(p1-p0)*t for t in np.linspace(0,1,n)]
    for it in range(3):
        c=np.array(c); d=np.gradient(c,axis=0); d/=np.linalg.norm(d,axis=1,keepdims=True); nc=[];w=[]
        for q,t in zip(c,d):
            u=np.array([-t[1],t[0]]); s=np.arange(-70,70,.25); pts=q+u*s[:,None]; v=nd.map_coordinates(mask.astype(float),[pts[:,1],pts[:,0]],order=1)>.5; k=len(s)//2
            if not v[k]:
                j=np.where(v)[0]; k=j[np.abs(j-k).argmin()] if len(j) else k
            a=k; 
            while a>0 and v[a-1]: a-=1
            b=k
            while b<len(s)-1 and v[b+1]: b+=1
            nc.append(q+u*(s[a]+s[b])/2); w.append(s[b]-s[a])
        c=np.array(nc); c=np.stack([nd.gaussian_filter1d(c[:,i],1.,mode='nearest') for i in(0,1)],1)
    return np.array(w),c
if __name__=='__main__':
    M=skin(A); Image.fromarray((M*255).astype(np.uint8)).save('tmp/o3mask.png')
    for z in(.60,.59,.58,.57,.54,.51,.50,.48,.47,.45,.43,.40,.37,.34,.31,.28,.26,.23,.20): 
        r=[q for q in runs(M[Y(z),100:330]) ]; print('%.2f y%d'%(z,Y(z)),[(a+100,b+100,round((b-a)*MM)) for a,b in r])
