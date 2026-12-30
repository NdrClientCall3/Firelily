import os; from PIL import Image,ImageDraw,ImageFont,ImageChops
os.chdir(os.path.dirname(os.path.abspath(__file__))+'/..'); T='steps/图/'; f=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',30); fs=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',22)
r1=Image.open('参考/真人1.jpg').convert('RGB'); r2=Image.open('参考/真人2.jpg').convert('RGB'); P1=Image.open('../../refs/脚/脚_提炼版.jpg').convert('RGB'); P2=Image.open('../../refs/脚/脚_各角度和骨骼.jpg').convert('RGB')
def cell(im,i,cols,w,h):
    c=im.crop((i%cols*w,i//cols*h+21,(i%cols+1)*w,(i//cols+1)*h)); b=ImageChops.difference(c,Image.new('RGB',c.size,(255,255,255))).point(lambda v:255 if v>24 else 0).getbbox(); return c.crop(b)
A=lambda i:cell(r1,i,4,620,560); B=lambda i:cell(r2,i,5,480,420)
V=[('正','正面',B(9),'真人（写生图）',(70,110,245,380),0),('内侧','内侧',A(3),'真人（解剖书）',(280,110,660,380),1),('外侧','外侧',A(5),'真人女孩',(690,110,1070,380),1),('后','后面',P2.crop((1110,110,1285,380)).transpose(0),'写实参考图（没找到真人正后方照片）',(1110,110,1285,380),1),
 ('顶','顶面',B(6),'真人女性',(1350,40,1530,420),1),('底','底面',A(4),'真人',(70,485,245,865),0),('内前半侧','内前半侧',B(5),'真人女性',(290,500,610,845),1),('外前半侧','外前半侧',A(2),'真人',(620,500,960,845),0),('外后半侧','外后半侧',B(11),'真人',(1000,540,1310,840),0)]
def fit(im,w,h):
    k=min(w/im.width,h/im.height); q=im.resize((max(1,int(im.width*k)),max(1,int(im.height*k))),3); o=Image.new('RGB',(w,h),(158,158,160)); o.paste(q,((w-q.width)//2,(h-q.height)//2)); return o
os.makedirs('out/对照',exist_ok=True); rows=[]
for n,t,real,rt,b,fl in V:
    H=900 if n in('顶','底') else 640; q=P1.crop(b); q=q.transpose(0) if fl else q
    # 正/顶/底 的参考是右脚图时翻成左脚
    I=[fit(Image.open(T+f'clay_{n}.png').convert('RGB'),900,H),fit(real,760,H),fit(q,760,H)]; o=Image.new('RGB',(2440,H+46),(255,255,255)); x=0; d=ImageDraw.Draw(o)
    for i,s in zip(I,(t+'：模型灰模',rt,'提炼版参考')): o.paste(i,(x,46)); d.text((x+6,4),s,fill=(20,20,20),font=f); x+=i.width+10
    o.save(f'out/对照/角度_{t}.png'); rows.append(o)
o=Image.new('RGB',(2440,sum(r.height+12 for r in rows)),(255,255,255)); y=0
for r in rows: o.paste(r,(0,y)); y+=r.height+12
o.save('out/脚_灰模.png')
def grid(st,names,cols,out,w=1000,h=720):
    I=[fit(Image.open(T+f'{st}_{n}.png').convert('RGB'),w,h) for n in names]; R=-(-len(I)//cols); o=Image.new('RGB',(cols*(w+8),R*(h+8)),(255,255,255)); [o.paste(i,(k%cols*(w+8),k//cols*(h+8))) for k,i in enumerate(I)]; return o
N=[v[0] for v in V]
grid('wire',N,3,'').save('out/脚_线框.png'); grid('toon',N+['趾近_正','趾近_内','趾近_外前'],3,'').save('out/脚_上色.png')
X=Image.open('参考/X光大图.jpg').convert('RGB'); g=Image.open('参考/骨骼图.jpg').convert('RGB'); lig=lambda i:i.point(lambda v:min(255,int((v/255)**.7*255)))
L=[('骨架 内侧',Image.open(T+'bone_内侧.png')),('自负重 X 光 侧位（翻转、转平）',lig(X.crop((0,20,1200,621)).rotate(-4.5,resample=3).transpose(0))),('骨骼图版 内侧',g.crop((620,40,1240,280)).transpose(0)),
 ('骨架 外侧',Image.open(T+'bone_外侧.png')),('骨骼图版 外侧',g.crop((1240,30,1860,265)).transpose(0)),('格氏解剖学 内侧',g.crop((0,20,620,265))),
 ('骨架 顶面',Image.open(T+'bone_顶.png')),('X 光 正位（翻成左脚、脚尖朝下）',lig(X.crop((1200,20,1760,1300)).transpose(1))),('骨骼图版 顶面',g.crop((0,585,350,1115)).transpose(0))]
o=Image.new('RGB',(3*908,2*610+1100),(255,255,255)); d=ImageDraw.Draw(o)
for k,(t,i) in enumerate(L): r=k//3; y=r*610; h=560 if r<2 else 1040; o.paste(fit(i.convert('RGB'),900,h),(k%3*908,y+44)); d.text((k%3*908+6,y+4),t,fill=(20,20,20),font=f)
o.save('out/脚_骨架.png')
