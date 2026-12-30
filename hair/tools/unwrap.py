import sys; sys.path.insert(0,'tools'); import numpy as np,hv
from shell import *; from sheet import *; from PIL import Image,ImageDraw,ImageFont; from math import *
g=Gen(); W,H=1800,900
ph=np.linspace(-180,180,W)[None]+np.zeros((H,1)); t=np.linspace(0,1.15,H)[:,None]+np.zeros((1,W)); P=g.p(ph,t); N=g.n(ph,t)
def proj(c,P):
    y,p=radians(c['yaw']),radians(c['pitch']); f=np.array([-sin(y),-cos(y),0]); b=f*cos(p)+np.array([0,0,sin(p)]); r=np.array([cos(y),-sin(y),0]); u=np.cross(b,r)
    q=radians(c.get('roll',0)); r,u=r*cos(q)+u*sin(q),u*cos(q)-r*sin(q); d=P-np.array([0,0,hv.ZC]); k=c['scale']/hv.S
    return c['u0']+d@r*k, c['v0']-d@u*k, b
def unwrap(vs,out):
    acc=np.zeros((H,W,3)); w=np.zeros((H,W,1))
    for v in vs:
        c=hv.CAM[v]; x,y,b=proj(c,P); a=np.asarray(Image.open(c['img']).convert('RGB'),float); f=np.clip(N@b,0,1)
        bx=c['box']; wh=c['wh']; ok=(x>bx[0])&(x<bx[0]+wh[0]-1)&(y>bx[1])&(y<bx[1]+wh[1]-1)
        s=a[np.clip(y.round().astype(int),0,a.shape[0]-1),np.clip(x.round().astype(int),0,a.shape[1]-1)]; k=(f**8*ok*(f>.12))[...,None]; acc+=s*k; w+=k
    im=Image.fromarray(np.clip(acc/np.maximum(w,1e-9),0,255).astype(np.uint8)); d=ImageDraw.Draw(im); fo=ImageFont.truetype('arial.ttf',15)
    for p in range(-180,181,15): X=(p+180)/360*W; d.line([(X,0),(X,H)],fill=(0,0,0) if p%30 else (255,255,255)); d.text((X+2,2),str(p),fill=(0,0,0),font=fo)
    for i in range(0,12): Y=i/11.5*H; d.line([(0,Y),(W,Y)],fill=(90,90,90)); d.text((2,Y+2),'%.1f'%(i/10),fill=(0,0,0),font=fo)
    im.save(out)
if __name__=='__main__':
    unwrap(['s0','s1','s2','s3','t2'],'tmp/unw_s.png'); unwrap(['h0','h1','h2','h3'],'tmp/unw_h.png'); unwrap(['r05'],'tmp/unw_05.png'); unwrap(['r01','r02'],'tmp/unw_01.png')
