# 发帽：外壳网格，和所有参考比轮廓
import sys; sys.path.insert(0,'tools'); import numpy as np
from shell import *; from sheet import *; from unwrap import proj; from PIL import ImageDraw
g=Gen(); ph=np.linspace(-180,180,73); 
def ov(v,k):
    im=ref(v,k); c=hv.CAM[v]; m=Image.new('L',im.size,0); d=ImageDraw.Draw(m); dl=ImageDraw.Draw(im)
    for lo,hi,smax in ((-180,-60,1.),(60,180,1.),(-60,60,.6)):
        P=np.stack([g.p(ph,np.full(73,t)) for t in np.linspace(0,smax,40)],1); k0=(ph>=lo-.1)&(ph<=hi+.1); Q=P[k0]; x,y,_=proj(c,Q); x=(x-c['box'][0])*k; y=(y-c['box'][1])*k
        for i in range(len(Q)-1):
            for j in range(39): d.polygon([(x[a,b],y[a,b]) for a,b in((i,j),(i+1,j),(i+1,j+1),(i,j+1))],fill=255)
        for i in range(0,len(Q),3): dl.line([(a,b) for a,b in zip(x[i],y[i])],fill=(60,120,220),width=1)
    m=np.asarray(m)>0; e=np.zeros_like(m); e[1:]|=m[1:]!=m[:-1]; e[:,1:]|=m[:,1:]!=m[:,:-1]; e[:-1]|=e[1:]; a=np.array(im); a[e]=(255,0,0); return Image.fromarray(a)
def fit(i,H): return i.resize((int(i.width*H/i.height),H))
out=sys.argv[1] if len(sys.argv)>1 else 'steps/step02_发帽.png'
col([row([ov(v,1.6) for v in('h0','h1','h2','h3')]),row([fit(ov(v,k),620) for v,k in(('r05',1.4),('r02',2.8),('r01',4),('r04',6),('r03',5))])]).save(out)
