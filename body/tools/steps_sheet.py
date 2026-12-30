import numpy as np
from PIL import Image,ImageDraw,ImageFont
S='../study/身体/A_0010-1018.jpg'; T=Image.open(S).convert('RGB'); R=Image.open('../refs/身体/B_四视图.jpg').convert('RGB'); Rw=Image.open('../refs/身体/B_布线.jpg').convert('RGB')
F=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',22)
SEC=[10+42*i for i in range(25)]
def tut(sec): i=SEC.index(sec); x,y=(i%5)*440,(i//5)*248; return T.crop((x,y,x+362,y+248))
AX=dict(f=221,b=1379)
def ref(v,cx,cz,w,h,im=Rw):
    x0=1011.5 if v=='s' else AX[v]; c=x0+cx*503.75*(-1 if v=='b' else 1); y=868-cz*503.75; return im.crop((int(c-w*251.9),int(y-h*251.9),int(c+w*251.9),int(y+h*251.9)))
def m(p): return Image.open('tmp/'+p+'.png').convert('RGB')
def sheet(o,rows,H=420):
    L=[]
    for r in rows:
        ims=[(t,i.resize((int(i.width*H/i.height),H),3)) for t,i in r]; c=Image.new('RGB',(sum(i.width+8 for _,i in ims),H+34),(250,250,250)); d=ImageDraw.Draw(c); x=0
        for t,i in ims: d.text((x+4,3),t,(20,20,20),F); c.paste(i,(x,34)); x+=i.width+8
        L.append(c)
    W=max(c.width for c in L); O=Image.new('RGB',(W,sum(c.height for c in L)),(250,250,250)); y=0
    for c in L: O.paste(c,(0,y)); y+=c.height
    O.save('steps/'+o+'_对照.png')
sheet('step01',[[('教程 52 秒',tut(52)),('我们：同角度低面',m('p1_a'))],[('参考 正面',ref('f',0,1.27,.3,.2)),('参考 侧面',ref('s',0,1.27,.3,.2)),('参考 背面',ref('b',0,1.27,.3,.2))],[('平滑加线 正面',m('p1_b')),('侧面',m('p1_c')),('背面',m('p1_d'))]])
sheet('step02',[[('教程 178 秒',tut(178)),('我们：同角度低面',m('p2_a'))],[('参考 侧面',ref('s',-.03,1.14,.6,.4)),('参考 正面',ref('f',0,1.14,.6,.4)),('参考 背面',ref('b',0,1.14,.6,.4))],[('平滑加线 侧面',m('p2_b')),('正面',m('p2_c')),('背面',m('p2_d'))]])
sheet('step03',[[('教程 262 秒',tut(262)),('我们：同角度低面',m('p3_a')),('教程 304 秒 膝',tut(304)),('我们：同角度低面',m('p3_b'))],[('参考 正面',ref('f',0,.5,.6,.9)),('平滑加线 正面',m('p3_c')),('参考 侧面',ref('s',-.03,.5,.6,.9)),('侧面',m('p3_d')),('参考 背面',ref('b',0,.5,.6,.9)),('背面',m('p3_e'))]],560)
sheet('step04',[[('教程 430 秒 俯视',tut(430)),('我们：同角度低面',m('p4_a')),('平滑加线 俯视',m('p4_b'))],[('参考 正面',ref('f',.2,1.03,.45,.45)),('平滑加线 正面',m('p4_c')),('参考 侧面',ref('s',-.02,1.03,.45,.45))],[('侧面',m('p4_d')),('参考 背面',ref('b',.2,1.03,.45,.45)),('背面',m('p4_e'))]])
