import numpy as np
from PIL import Image
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
S='D:/文件/claude_temp/claude/s/993702849128/scratchpad/prof/'
im=np.asarray(Image.open('G:/Firelily_game/model3d/refs/身体/身体_比例_提炼版.jpg').convert('L')).astype(float); sub=im[40:880,690:930]
from scipy import ndimage as nd
bgrow=np.median(np.c_[sub[:,:12],sub[:,-12:]],axis=1)[:,None]; g=nd.gaussian_gradient_magnitude(sub,1.0)
m=np.abs(sub-bgrow)>16; m=nd.binary_fill_holes(nd.binary_closing(m,iterations=3)); l,n=nd.label(m); m=l==(np.argmax(nd.sum(m,l,range(1,n+1)))+1)
ys=np.where(m.any(1))[0]; top=ys.min(); bot=ys[-1]; k=1600/(bot-top); print('ref px',top,bot)
R=[]
for y in range(top,bot+1):
    x=np.where(m[y])[0]; z=(bot-y)*k/1000
    if .55<=z<=1.28: R.append((z,x.min()*k,x.max()*k))
R=np.array(R); B=np.load(S+'body.npy')
f,ax=plt.subplots(1,3,figsize=(13,9)); x0=np.interp(1.0,R[::-1,0],(R[::-1,1]+R[::-1,2])/2)
ax[0].plot(R[:,1]-x0,R[:,0]); ax[0].plot(R[:,2]-x0,R[:,0]); ax[0].set_title('ref clothed side')
ax[1].plot(B[:,3],B[:,0]); ax[1].plot(B[:,4],B[:,0]); ax[1].plot(B[:,1],B[:,0],':'); ax[1].plot(B[:,2],B[:,0],':'); ax[1].set_title('ours body side')
for a in ax[:2]: a.set_xlim(-160,160); a.set_ylim(.55,1.28); a.set_aspect(1000); a.grid(alpha=.3)
ax[2].imshow(sub,cmap='gray'); ax[2].contour(m,[.5],colors='r',linewidths=.6); plt.tight_layout(); plt.savefig(S+'prof.png',dpi=80)
for z in (1.22,1.16,1.10,1.04,.98,.92,.86,.80,.74,.68):
    i=np.argmin(abs(R[:,0]-z)); j=np.argmin(abs(B[:,0]-z)); print('z%.2f ref f%5.0f b%5.0f d%4.0f | ours f%5.0f b%5.0f d%4.0f w%4.0f'%(z,R[i,1]-x0,R[i,2]-x0,R[i,2]-R[i,1],B[j,3],B[j,4],B[j,4]-B[j,3],B[j,5]))
