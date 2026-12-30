import numpy as np,sys; sys.path.insert(0,'tools')
from PIL import Image; from scipy import ndimage as nd; import hv
P=hv.S/hv.k_
out={}
for v in ('h0','h1','h2','h3'):
    c=hv.CAM[v]; x,y=c['box']; w,h=c['wh']; a=np.asarray(Image.open(c['img']).convert('RGB').crop((x,y,x+w,y+h)),float)
    bg=np.median(np.concatenate([a[:,:8],a[:8].repeat(1,0)[:, :8]]).reshape(-1,3),0)
    bgr=a[:, :4].mean(1)[:,None]
    d=np.abs(a-np.asarray(bgr)).max(2); m=nd.binary_opening(d>12,iterations=1); m=nd.binary_fill_holes(m); l,n=nd.label(m); s=nd.sum(m,l,range(1,n+1)); m=l==1+np.argmax(s); out[v]=m
    Image.fromarray((m*255).astype(np.uint8)).save('tmp/sil_%s.png'%v)
    print(v)
    for r in range(20,390,14):
        q=np.where(m[r])[0]
        if len(q): print('z=%.3f'%(1.295+(c['v0']-y-r)*P), '%.4f %.4f'%((q[0]+x-c['u0'])*P,(q[-1]+x-c['u0'])*P))
np.savez('tmp/sil.npz',**out)
