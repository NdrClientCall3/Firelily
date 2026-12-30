# 量原图和参考图的外轮廓：每个高度到头中轴的左右距离（毫米，头的世界尺寸）。python outline.py -> tmp/outline_ref.json、tmp/ref/mask_*.png
import sys,json,numpy as np; sys.path.insert(0,'tools')
from PIL import Image; from scipy import ndimage as nd; import hv
Z=dict(头顶下=1.600,头带=1.565,额=1.500,眉=1.450,眼=1.410,耳垂=1.365,嘴=1.335,下巴=1.300,发尾=1.275)
def big(m): m=nd.binary_fill_holes(m); l,n=nd.label(m); return l==1+np.argmax(nd.sum(m,l,range(1,n+1)))
def mask(v):
    c=hv.CAM[v]; im=Image.open(c['img']); al=np.asarray(im.convert('RGBA'),float); a=al[...,:3]; H=a.max(2)-a.min(2)
    if v[0]=='h':
        x,y=c['box']; w,h=c['wh']; s=a[y:y+h,x:x+w]; d=np.abs(s-s[:,:4].mean(1)[:,None]).max(2); m=np.zeros(a.shape[:2],bool); m[y:y+h,x:x+w]=big(nd.binary_opening(d>12)); return m
    # 发色：黄、偏暖；再加头带和脸（孔洞由 fill 补），背面图用色相和背景分
    r,g,b=a[...,0],a[...,1],a[...,2]; hair=(r>140)&(r-b>34)&(g-b>21)&(r-g<62)&(al[...,3]>120)
    if v=='r04': hair&=np.arange(a.shape[0])[:,None]<103
    m=np.zeros_like(hair); x,y=c['box']; w,h=c['wh']; m[y:y+h,x:x+w]=hair[y:y+h,x:x+w]; m=nd.binary_closing(m,iterations=2); m=nd.binary_dilation(big(m),iterations=2 if v=='r05' else 1); return m
def body(m,v):                                        # 去掉细长飘发，只留主体
    r=max(1,int(round((9 if v!='r05' else 14)/1000/(hv.S/hv.CAM[v]['scale'])))); y,x=np.ogrid[-r:r+1,-r:r+1]; return nd.binary_opening(np.pad(m,r),structure=x*x+y*y<=r*r)[r:-r,r:-r]&m
def cut(m,v):
    c=hv.CAM[v]; px=hv.S/c['scale']; q=np.radians(c.get('roll',0)); p=np.radians(c['pitch']); o={}
    for k,z in Z.items():
        t=np.arange(-.26,.26,.0005); up=(z-hv.ZC)*np.cos(p)            # 图上往上的距离；俯仰用头中轴近似
        u=c['u0']+(t*np.cos(q)+0*up)/px; best=None
        for sg in (1,):
            U=c['u0']+(t*np.cos(q)-up*np.sin(q)*sg*SG)/px; V=c['v0']-(up*np.cos(q)+t*np.sin(q)*sg*SG)/px
            i=np.clip(np.round(V).astype(int),0,m.shape[0]-1); j=np.clip(np.round(U).astype(int),0,m.shape[1]-1); h=t[m[i,j]]
            best=(round(h.min()*1000,1),round(h.max()*1000,1)) if len(h) else None
        o[k]=best
    return o
SG=-1
out={}
for v in ('h0','h1','h2','h3','r01','r02','r04','r05','r03'):
    m=mask(v); 
    if v=='r05':
        import itertools
    out[v]=cut(m,v); out[v+'_主体']=cut(body(m,v),v); c=hv.CAM[v]; im=np.asarray(Image.open(c['img']).convert('RGB')).copy(); ed=m^nd.binary_erosion(m); im[ed]=(255,0,0); bb=body(m,v); im[bb^nd.binary_erosion(bb)]=(0,200,0); x,y=c['box']; w,h=c['wh']
    q=np.radians(c.get('roll',0)); px=hv.S/c['scale']; k=900/h; I=Image.fromarray(im[y:y+h,x:x+w]).resize((int(w*k),900),Image.NEAREST); from PIL import ImageDraw; d=ImageDraw.Draw(I)
    for z in Z.values():
        up=(z-hv.ZC)*np.cos(np.radians(c['pitch'])); P=[((c['u0']+(t*np.cos(q)-up*np.sin(q)*SG)/px-x)*k,(c['v0']-(up*np.cos(q)+t*np.sin(q)*SG)/px-y)*k) for t in (-.22,0,.22)]; d.line(P,fill=(0,0,255),width=1); d.ellipse([P[1][0]-4,P[1][1]-4,P[1][0]+4,P[1][1]+4],outline=(0,160,0),width=2)
    I.save('tmp/ref/mask_%s.png'%v); print(v,out[v]); print('   主体',out[v+'_主体'])
json.dump(out,open('tmp/outline_ref.json','w'),ensure_ascii=False)
