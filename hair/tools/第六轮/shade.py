# 把法线/AO 通道按学来的 matcap（球谐）上灰，和参考并排
import numpy as np, sys, os
from img import *; import cams
try: import OpenImageIO as oiio
except ImportError: oiio=None
from math import *
import os as _o
R=_o.path.join(_o.path.dirname(_o.path.abspath(__file__)),'..','..','refs','泥塑','')
def exr(p):
    b=oiio.ImageBuf(p); s=b.spec(); a=np.asarray(b.get_pixels(oiio.FLOAT)); n=list(s.channelnames)
    g=lambda key:[i for i,c in enumerate(n) if key in c]
    N=a[...,g('Normal')]; 
    ao=a[...,g('AO')][...,0]; al=a[...,[i for i,c in enumerate(n) if 'Combined' in c and c.endswith('A')][0]]
    ch=[n[i].split('.')[-1] for i in g('Normal')]; N=N[...,[ch.index(c) for c in 'XYZ']]
    return N,ao,al
def camN(N,v):
    t,p=radians(v['yaw']),radians(v['pitch']); r=np.array([cos(t),-sin(t),0]); f=np.array([-sin(t),-cos(t),0]); b=f*cos(p)+np.array([0,0,sin(p)]); u=np.cross(b,r)
    M=np.stack([r,u,b],1); n=N@M; return n/np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1e-6)
def basis(n,deg=5):
    x,y,z=n[...,0],n[...,1],n[...,2]; o=[]
    for i in range(deg+1):
        for j in range(deg+1-i):
            o.append(x**i*y**j); 
            if i+j<deg: o.append(x**i*y**j*z)
    return np.stack(o,-1)
MC='tmp/matcap.npz'
def shade(n,ao):
    if os.path.exists(MC):
        C=np.load(MC)['C']; c=basis(n)@C
    else: c=np.repeat((.42+.3*np.clip(n@np.array([-.1,.45,.88]),0,1))[...,None],3,2)
    return np.clip(c,0,1)*(.8+.2*np.clip(ao,0,1)[...,None])
def ref(v,k=1):
    c=cams.CAM[v]; a=load(R+c['img']); x,y=c['box']; a=np.pad(a,((0,0),(20,20),(0,0)),'edge')[y:y+cams.H,x+20:x+20+cams.W]
    return a if k==1 else resize(a,int(cams.H*k),int(cams.W*k))
def model(pre,v,bg=.67):
    N,ao,al=exr(pre+'_'+v+'.exr'); n=camN(N,cams.CAM[v]); c=shade(n,ao); return c*al[...,None]+bg*(1-al[...,None]),al,n
def outline(al): 
    m=al>.5; e=np.zeros_like(m); e[1:]|=m[1:]!=m[:-1]; e[:,1:]|=m[:,1:]!=m[:,:-1]; return e
if __name__=='__main__':
    pre,out,vs=sys.argv[1:4]; rows=[[],[],[]]; sil=np.load('tmp/sil2.npz') if os.path.exists('tmp/sil2.npz') else None
    for v in vs.split(','):
        m,al,n=model(pre,v); k=al.shape[0]/cams.H; r=ref(v,k); o=r*.6+.35; 
        o[outline(al)]=(1,0,0)
        if sil is not None:
            e=outline(resize(sil[v].astype(np.float32),*al.shape)[...,0]); o[e]=(0,.2,1)
        rows[0].append(r);rows[1].append(m);rows[2].append(o)
    save(out,np.concatenate([np.concatenate(r,1) for r in rows],0))
