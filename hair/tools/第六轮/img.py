# 图像读写和小工具（Blender 自带 python：numpy + OpenImageIO）
import numpy as np
try: import OpenImageIO as oiio
except ImportError: oiio=None
def load(p):
    if oiio is None:
        from PIL import Image; return np.asarray(Image.open(p).convert('RGB'),np.float32)/255
    b=oiio.ImageBuf(p); a=b.get_pixels(oiio.FLOAT); return np.asarray(a)[...,:3].astype(np.float32)
def loada(p):
    b=oiio.ImageBuf(p); return np.asarray(b.get_pixels(oiio.FLOAT)).astype(np.float32)
def save(p,a):
    a=np.clip(np.asarray(a,np.float32),0,1).copy()
    if a.ndim==2: a=np.repeat(a[...,None],3,2)
    if oiio is None:
        from PIL import Image; Image.fromarray((a[...,:3]*255+.5).astype(np.uint8)).save(p); return
    s=oiio.ImageSpec(a.shape[1],a.shape[0],a.shape[2],oiio.UINT8)
    b=oiio.ImageBuf(s); b.set_pixels(oiio.ROI(),np.ascontiguousarray(a)); b.write(p)
def resize(a,h,w):
    if oiio is None:
        from PIL import Image; c=a if a.ndim==3 else a[...,None]
        return np.stack([np.asarray(Image.fromarray(np.ascontiguousarray(c[...,i],np.float32),'F').resize((w,h),Image.LANCZOS)) for i in range(c.shape[2])],-1)
    a=np.ascontiguousarray(a.astype(np.float32)); 
    if a.ndim==2: a=a[...,None]
    b=oiio.ImageBuf(oiio.ImageSpec(a.shape[1],a.shape[0],a.shape[2],oiio.FLOAT)); b.set_pixels(oiio.ROI(),a)
    r=oiio.ImageBufAlgo.resize(b,roi=oiio.ROI(0,w,0,h,0,1,0,a.shape[2])); return np.asarray(r.get_pixels(oiio.FLOAT)).reshape(h,w,-1)
def flood(free,seeds):
    m=np.zeros_like(free); 
    for y,x in seeds: m[y,x]=free[y,x]
    while True:
        n=m.copy()
        n[1:]|=m[:-1]; n[:-1]|=m[1:]; n[:,1:]|=m[:,:-1]; n[:,:-1]|=m[:,1:]
        n&=free
        # 行列快速传播
        if (n==m).all(): return m
        m=n
