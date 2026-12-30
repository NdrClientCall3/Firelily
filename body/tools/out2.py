import numpy as np
from PIL import Image,ImageDraw,ImageFont
F=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',24); H=1000
def put(rows,o,H=1000):
    L=[]
    for r in rows:
        c=Image.new('RGB',(sum(int(i.width*H/i.height) for _,i in r),H+36),(250,250,250)); d=ImageDraw.Draw(c); x=0
        for t,i in r: w=int(i.width*H/i.height); c.paste(i.convert('RGB').resize((w,H),3),(x,36)); d.text((x+8,3),t,(0,0,0),F); x+=w
        L.append(c)
    O=Image.new('RGB',(max(c.width for c in L),sum(c.height for c in L)),(250,250,250)); y=0
    for c in L: O.paste(c,(0,y)); y+=c.height
    O.save(o)
R=Image.open('../refs/身体/B_四视图.jpg').convert('RGB'); ref=lambda x0:R.crop((x0,45,x0+380,885)); m=lambda p:Image.open('tmp/'+p+'.png')
k=(821-294)/806; r03=Image.open('tmp/03.png').convert('RGB').crop((int(494-190*k),int(294-17*k),int(494+190*k),int(294+823*k)))
put([[('参考 正面',ref(31)),('参考 半侧',ref(429)),('参考 正侧',ref(825)),('参考 背面',ref(1189)),('原图 03',r03)],[('模型 正面',m('o_f')),('半侧',m('o_q')),('正侧',m('o_s')),('背面',m('o_b')),('俯 25 度',m('o_t'))]],'out/对照_四视图.png')
A=[(f'{i*30} 度',m(f'o_a{i}')) for i in range(12)]; put([A[:6],A[6:]],'out/各角度.png',860)
put([[('正面',m('t_f')),('半侧',m('t_q')),('正侧',m('t_s')),('背面',m('t_b')),('俯 25 度',m('t_t')),('原图 03',r03)]],'out/上色.png',1260)
G=[(n,m('o_h%d'%i)) for i,n in enumerate(('外侧（手背）','前侧（拇指）','内侧（掌心）','后侧','前外','后外','前内','俯看'))]; put([G[:4],G[4:]],'out/手_各角度.png',560)
