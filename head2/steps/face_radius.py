# 眼周脸面的半径表 R(方位角, 高)：闭眼时的皮肤面，网页里眼区变形沿它滑。写到 web/models/face_radius.bin（64×48 float32，方位角 0..1.35 弧度，高 1.295+(70..300)像素）
import os,sys; H=os.path.dirname(os.path.abspath(__file__)); os.chdir(H+'/../../head'); sys.path[:0]=['.','tools','steps']
import numpy as np, feat
from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator
from scipy.ndimage import gaussian_filter
h=feat.Head(); E=feat.Eye(h); q=feat.pose(h,E,'e_closed'); V=q.V[np.unique(h.S.F[h.keep])]; V=V[(V[:,1]>-60)&(V[:,2]>40)&(V[:,2]<330)&(V[:,0]>-60)]
ph=np.arctan2(V[:,0],V[:,1]); r=np.hypot(V[:,0],V[:,1]); z=V[:,2]
o=np.argsort(-r); k=np.round(np.c_[ph*200,z],0)[o]; _,u=np.unique(k,axis=0,return_index=True); i=o[u]      # 同一方向取最外层
A,Z=np.meshgrid(np.linspace(0,1.35,64),np.linspace(70,300,48)); X=np.c_[ph[i]*180,z[i]]; R=LinearNDInterpolator(X,r[i])(A*180,Z); R=np.where(np.isfinite(R),R,NearestNDInterpolator(X,r[i])(A*180,Z)); G=gaussian_filter(R,.7); print('范围',R.min(),R.max(),'抹匀改动',np.abs(G-R).max().round(2))
G.astype('<f4').__mul__(.29/428).astype('<f4').tofile(H+'/../web/models/face_radius.bin')
