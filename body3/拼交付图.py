from PIL import Image,ImageDraw,ImageFont
O=lambda p:Image.open(p).convert('RGB'); ft=lambda n:ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',n)
def lab(im,t,n=30,c='#fff',b='#000'): d=ImageDraw.Draw(im); w=d.textlength(t,font=ft(n)); d.rectangle((0,0,w+16,n+14),fill=b); d.text((8,3),t,font=ft(n),fill=c); return im
def top(im,t): o=Image.new('RGB',(im.width,im.height+56),'#000'); o.paste(im,(0,56)); ImageDraw.Draw(o).text((10,4),t,font=ft(34),fill='#fff'); return o
H=1320
r=O('../../assets/ref/03_door_key.webp').crop((380,280,600,830)); r=r.resize((int(220*1.94*1.2),int(550*1.94*1.2)),3); q=Image.new('RGB',(r.width,H),'#222'); q.paste(r,(0,(H-r.height)//2))
b=O('底图/底图.png').crop((1330-365,0,1900,1060)).resize((int(935*H/1060),H),3)
s=O('tmp/剪影.png'); o=Image.new('RGB',(s.width+b.width+q.width,H+56),'#fff'); o.paste(top(s,'模型：正 / 半侧 / 侧 / 背半侧 / 背'),(0,0)); o.paste(top(b,'我画的底图（遮头）'),(s.width,0)); o.paste(top(q,'原图 03'),(s.width+b.width,0)); o.save('out/1_剪影.png')
g=O('tmp/灰模.png'); t=O('tmp/俯.png').resize((g.width,int(700*g.width/2460)),3); o=Image.new('RGB',(g.width,g.height+t.height)); o.paste(g,(0,0)); o.paste(t,(0,g.height)); top(o,'侧光灰模，套代用短袖短裤').save('out/2_灰模.png')
top(O('tmp/线框.png'),'线框：成品控制网，全四边面').save('out/3_线框.png')
a=top(O('tmp/臂.png').crop((0,60,1920,1000)),'左臂：正 / 外侧 / 背 / 内侧'); l=top(O('tmp/腿.png'),'左腿：正 / 外侧 / 背 / 内侧'); o=Image.new('RGB',(1920,2052)); o.paste(a,(0,0)); o.paste(l,(0,996)); o.save('out/4_胳膊和腿.png')
A=(3,860,512); B=(4,640,381)
def vid(f,i,g): c,w,h=g; return O(f'教程/{f}.jpg').crop((i%c*w,i//c*h,i%c*w+w,i//c*h+h)).resize((640,381),3)
def my(f,k=0,n=1): im=O(f'tmp/{f}.png'); w=im.width//n; im=im.crop((w*k,0,w*k+w,im.height)); im.thumbnail((640,381)) if im.width>640 else None; r=Image.new('RGB',(640,381),(60,60,60)); s=min(640/im.width,381/im.height); im=im.resize((int(im.width*s),int(im.height*s)),3); r.paste(im,((640-im.width)//2,(381-im.height)//2)); return r
L=[('2:28 脖口 8 边往下挤',vid('b1',5,A),my('s01_149')),('2:47 袖口整圆、挪位',vid('b2',6,A),my('s01_167')),('3:11 仰视挪圆底口',vid('b3',5,A),my('s01_191',0,3)),('3:13 肩胸正面',vid('b3',7,A),my('s01_191',1,3)),('3:37 从胯过肩切一圈',vid('c4',9,A),my('s02_217')),('3:41 腿口 8 点整圆',vid('c4',11,A),my('s02_223')),
('3:55 腿挤到踝',vid('c5',6,A),my('s02_235')),('5:13 侧面抓出 S 背',vid('c9',1,B),my('s02_313')),('5:32 胳膊挤到手腕',vid('c10',0,B),my('s02_328')),('24:09 膝和小腿抓形',vid('e3',6,B),my('k_1449')),('25:06 肩背揉顺',vid('e4',9,B),my('k_1506')),('26:52 放下手臂后修背面',vid('e6',5,B),my('k_1612'))]
o=Image.new('RGB',(640*4,3*(381*2+16)),'#111')
for i,(t,v,y) in enumerate(L): X=i%4*640; Y=i//4*(381*2+16); o.paste(lab(v,'视频 '+t,24,'#ff0'),(X,Y)); o.paste(lab(y,'我的',24),(X,Y+381))
o.save('out/5_视频对照.png')
