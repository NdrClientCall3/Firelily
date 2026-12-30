import sys; sys.path[:0]=["."]
import feat,numpy as np
h=feat.Head(); x=np.arange(-150,151,3.); z=np.arange(60,381,4.); X,Z=np.meshgrid(x,z); f=h.skin(X,Z)
for r in f:
    k=np.isfinite(r); r[~k]=np.interp(x[~k],x[k],r[k])
np.savez('tmp/skin.npz',x=x,z=z,f=f)
