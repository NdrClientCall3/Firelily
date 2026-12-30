# 脸影阈值图：手画几个灯位的影形，按距离场插值成一张图。灯从她右侧(-x)来，影子在 +x；灯换边时着色器左右镜像。
# python(带 numpy scipy) web/tools/facemap.py  →  models/face_shadow.bin（512×512 uint16，值/65535×180 = 灯转到多少度时这一点变暗）
# 坐标：正面图像素 (离中线 u, 纵向 v)，1 像素 .678 毫米，v=600 是下巴；脸侧面往后转的地方 u 继续变大：u=|x|+.6*max(0,.075-z)
import numpy as np, os, sys
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter
from scipy.interpolate import PchipInterpolator, CubicSpline
from matplotlib.path import Path
K=.000678; N=512; U0=.06; UG=1.4; Y0,Y1=1.27,1.49
step=.4; U=np.arange(-240,240+step,step); V=np.arange(300,642,step); uu,vv=np.meshgrid(U,V)
def poly(p,m=10):                                      # 圆角多边形
    p=np.array(p,float); q=np.vstack([p,p[:1]]); return CubicSpline(np.arange(len(q)),q,bc_type='periodic')(np.linspace(0,len(p),len(p)*m+1))
inside=lambda p: Path(p).contains_points(np.c_[uu.ravel(),vv.ravel()]).reshape(uu.shape)
NOSE=[(2.7,487.8),(3.1,483),(8.6,473.6),(10.4,473.6),(12.2,483.6),(10.8,487)]     # 背光侧鼻翼上一小块：内侧贴着鼻梁留一线亮，往外上方斜，内下角接原图那笔短竖线
def nose(s,sg=1,c=(3,486)):
    p=np.array(NOSE,float); p=(p-c)*s+c; p[:,0]*=sg
    for _ in range(3): q=np.roll(p,-1,0); p=np.stack([p*.82+q*.18,p*.18+q*.82],1).reshape(-1,2)        # 削角：只圆一点点，保持尖的方向
    return inside(p)
def side(t): t=np.array(t,float); return uu>PchipInterpolator(t[:,0],t[:,1],extrapolate=True)(np.clip(vv,t[0,0],t[-1,0]))
TRI=[(44,468),(80,464.5),(116,463),(104,488),(80,517),(66,506)]                                        # 眼下的三角亮面
def tri(s,c=(80,482)): p=(np.array(TRI,float)-c)*s+c; return inside(poly(p))
KEY=[(0,nose(.3)),(9,nose(.78)),(28,nose(1.)),
 (42,nose(1.22)|side([(300,176),(400,172),(440,166),(480,158),(520,140),(560,112),(590,80),(615,52)])),
 (57,nose(1.5)|side([(300,112),(360,112),(400,118),(440,132),(470,128),(500,112),(540,88),(575,58),(600,36),(615,24)])),
 (72,side([(300,34),(360,30),(400,22),(430,11),(455,5),(470,2),(484,1.5),(492,5),(505,7),(525,5),(538,7),(552,3),(575,9),(615,4)])&~tri(1.)),
 (90,side([(300,8),(360,0),(400,-7),(430,-7),(455,-2),(470,1),(484,0),(492,-3),(505,-4),(525,-5),(538,-2),(552,-7),(575,-3),(615,-2)])&~tri(.6)),
 (112,side([(300,-58),(360,-62),(400,-66),(440,-60),(480,-68),(520,-62),(560,-46),(590,-30),(615,-14)])&~nose(1.25,-1)),
 (140,side([(300,-112),(400,-120),(440,-118),(480,-120),(530,-104),(580,-62),(615,-28)])&~nose(.8,-1)),
 (176,np.ones_like(uu,bool))]
m=np.zeros_like(uu,bool); L=[]
for a,k in KEY: m=m|k; L.append((a,m.copy()))
T=np.full(uu.shape,180.); done=L[0][1].copy(); T[done]=-0. ; T[done]=0
for (a0,m0),(a1,m1) in zip(L,L[1:]):
    r=m1&~m0; d0=edt(~m0); d1=edt(m1) if not m1.all() else np.minimum(np.minimum(uu+250,250-uu),60)/step
    T[r]=(a0+(a1-a0)*d0/(d0+d1+1e-6))[r]
B=gaussian_filter(T,11); k=np.maximum(np.clip((gaussian_filter(T,4)-50)/10,0,1),np.clip((np.abs(uu)-19)/8,0,1)); T=gaussian_filter(T,1.6)*(1-k)+B*k          # 大块的影边抹圆，鼻影保持利落
s=(np.arange(N)+.5)/N*2-1; a=np.abs(s); ux=np.sign(s)*a*U0/np.maximum(UG-a,1e-6)/K; vy=600-(Y0+(np.arange(N)+.5)/N*(Y1-Y0)-1.295)/K
from scipy.ndimage import map_coordinates
gx,gy=np.meshgrid((ux-U[0])/step,(vy-V[0])/step); O=map_coordinates(T,[gy,gx],order=1,mode='nearest')
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','models','face_shadow.bin'); np.round(np.clip(O,0,180)/180*65535).astype('<u2').tofile(D)
if len(sys.argv)>1:
    from PIL import Image; Image.fromarray((T/180*255).astype(np.uint8)).save(sys.argv[1]+'/facemap.png'); Image.fromarray(np.hstack([(~(T<=x)*255).astype(np.uint8)[::2,::2] for x in (15,28,42,57,72,90,112,140)])).save(sys.argv[1]+'/facekeys.png')
print('ok',O.min(),O.max(),os.path.getsize(D))
