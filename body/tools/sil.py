# 从 B_四视图 抠四个人的剪影 -> tmp/sil.npz；像素 -> 米: z=(868-y)/503.75
import numpy as np
from PIL import Image
from scipy import ndimage as nd
a=np.asarray(Image.open('../refs/身体/B_四视图.jpg').convert('RGB')).astype(np.float32).mean(2)
H,W=a.shape
bg=np.stack([np.median(np.c_[a[:,:30],a[:,-30:]],1)]*W,1)
yy,xx=np.mgrid[:H,:W]
# 背景用远离人物的点拟合二次面
m=np.ones_like(a,bool); m[40:890]=False
for x0,x1 in((0,40),(400,450),(785,900),(1090,1190),(1560,1600)): m[:,x0:x1]=True
X=lambda x,y:np.stack([np.ones_like(x),x,y,x*x,x*y,y*y,x**3,y**3,x*x*y,x*y*y],-1)
u=xx/800.-1; v=yy/450.-1
C=np.linalg.lstsq(X(u[m],v[m]),a[m],rcond=None)[0]; B=X(u,v)@C
d=np.abs(a-B); f=d<9
lab,n=nd.label(f); keep=np.unique(np.r_[lab[0],lab[-1],lab[:,0],lab[:,-1]]); bgm=np.isin(lab,keep[keep>0])
s=~bgm; s=nd.binary_opening(s,iterations=1); lab,n=nd.label(s); sz=nd.sum(s,lab,range(1,n+1))
s=np.isin(lab,[i+1 for i in range(n) if sz[i]>5000]); print(n,[int(z) for z in sz if z>5000])
np.savez_compressed('tmp/sil.npz',s=s)
Image.fromarray((np.where(s,a,255-0*a)).astype(np.uint8)).save('tmp/sil.png')
