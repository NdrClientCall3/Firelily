# 每个视角 400x600 的参考剪影，颈部下面补满
import numpy as np; from img import *; import cams
d=np.load('tmp/sil.npz'); o={}
for v,c in cams.CAM.items():
    x,y=c['box']; m=d['p'].copy()
    if v[0]=='q':
        m=d['c'].copy(); m[1:-1,1:-1]&=d['c'][:-2,1:-1]&d['c'][2:,1:-1]&d['c'][1:-1,:-2]&d['c'][1:-1,2:]
    X0,X1=[(0,407),(407,790),(790,1184),(1184,1600)][int(v[1])]
    s=np.zeros_like(m); s[:,X0:X1]=m[:,X0:X1]
    if v!='q3':
        for r in range(620,900):
            w=np.where(s[r])[0]; w=w[(w>c['box'][0]+40)&(w<c['box'][0]+345)]
            if len(w)>3 and not(v=='p3' and r>660): s[r,w[0]:w[-1]+1]=1
    s=np.pad(s,((0,0),(20,20)))[y:y+cams.H,x+20:x+20+cams.W]; o[v]=s
np.savez_compressed('tmp/sil2.npz',**o); save('tmp/sil2.png',np.concatenate([o[v].astype(float) for v in o],1)[::2,::2])
