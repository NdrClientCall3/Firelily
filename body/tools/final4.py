import numpy as np
from PIL import Image,ImageDraw,ImageFont
F=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',24); H=1000
def put(rows,o):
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
put([[('参考 正面',ref(31)),('参考 半侧',ref(429)),('参考 正侧',ref(825)),('参考 背面',ref(1189)),('原图 03',r03)],[('模型 正面',m('vs_f')),('半侧',m('vs_q')),('正侧',m('vs_s')),('背面',m('vs_b')),('背面偏 15 度',m('c_b1'))]],'steps/第4步_整体对照.png')
put([[('俯 25 度 正面',m('c_t0')),('俯 25 度 半侧',m('c_t1')),('走线 正面',m('c_k0')),('走线 半侧',m('c_k1')),('走线 正侧',m('c_k2')),('走线 背面',m('c_k3'))]],'steps/第4步_俯视和走线.png')
# 露出部分的轮廓误差（腿、手臂），像素=参考像素
s=np.load('tmp/sil.npz')['s']
for v,x0,ys in(('f',31,(552,815)),('s',825,(552,815)),('b',1189,(552,815)),('q',429,(560,815))):
    a=np.asarray(m('vs_'+v).convert('RGB').resize((380,840),3)).astype(float); k=np.abs(a-a[2,2]).max(2)>12; E=[]
    for y in range(*ys):
        f=lambda r:np.where(np.diff(np.r_[0,r.astype(int),0]))[0]; p,q=f(k[y-45]),f(s[y,x0:x0+380])
        if len(p)==len(q): E+=list(np.abs(p-q))
    print(v,'腿轮廓 平均/95%% 误差 %.2f / %.2f 参考像素（1 像素=2 毫米）'%(np.mean(E),np.percentile(E,95)))
