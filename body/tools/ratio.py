# out/比例_对照原图.png：原图 03、收窄前、收窄后（同身高、背面偏 12 度，加高度刻度）；S_四视图 正面和模型正面
import numpy as np
from PIL import Image,ImageDraw,ImageFont
F=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',26); f2=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',18); K=700.; w,h=600,1180; top=1.645                                                                # 每米像素；画面上沿高度
def fit(im,zt,zb,yt,yb,xc):                                      # 原图里 yt,yb 两行对应高度 zt,zb，xc 为身体中线
    k=(zt-zb)*K/(yb-yt); im=im.resize((round(im.width*k),round(im.height*k)),3); o=Image.new('RGB',(w,h),(230,230,230)); o.paste(im,(round(w/2-xc*k),round((top-zt)*K-yt*k))); return o
o3=fit(Image.open('../../assets/ref/03_door_key.webp').convert('RGB'),1.60,0,294,821,497); S=fit(Image.open('../refs/身体/S_四视图.jpg').convert('RGB').crop((0,0,420,900)),1.60,0,62,868,221); m=lambda p:Image.open(p).convert('RGB').resize((w,h),3)
I=[('原图 03',o3),('收窄前',m('tmp/ro_a.png')),('收窄后',m('tmp/rn_a.png')),('S_四视图 正面',S),('收窄后 正面',m('tmp/rn_b.png'))]
O=Image.new('RGB',(len(I)*(w+8)+60,h+44),(250,250,250)); d=ImageDraw.Draw(O)
for i,(t,im) in enumerate(I): O.paste(im,(60+i*(w+8),44)); d.text((66+i*(w+8),5),t,(0,0,0),F)
for z in np.arange(0,1.61,.1): y=44+(top-z)*K; d.line([(44,y),(O.width,y)],fill=(220,70,60) if abs(z*2-round(z*2))<1e-6 else (150,170,200),width=1); d.text((4,y-12),'%.1f'%z,(90,90,90),f2)
O.save('out/比例_对照原图.png')
