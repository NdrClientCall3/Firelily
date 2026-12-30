from PIL import Image, ImageDraw, ImageFont, ImageOps
F=lambda s:ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',s); O=Image.open; BG=(58,59,62)
R=O('G:/Firelily_game/model3d/refs/手/手_提炼版.jpg').convert('RGB'); rc=lambda x,y,f=0:(lambda i:ImageOps.mirror(i) if f else i)(R.crop((x*320+4,y*450+4,x*320+316,y*450+446)))
def fit(im,w,h,bg=(172,172,172)): im=im.convert('RGB'); im=ImageOps.contain(im,(w,h),Image.LANCZOS); o=Image.new('RGB',(w,h),bg); o.paste(im,((w-im.width)//2,(h-im.height)//2)); return o
def sheet(rows,out,title,gap=10):
    """rows: [[(图, 字)...]...]"""
    hh=[max(i.height for i,_ in r)+34 for r in rows]; W=max(sum(i.width+gap for i,_ in r) for r in rows)+gap; o=Image.new('RGB',(W,sum(hh)+gap*len(rows)+58),BG); d=ImageDraw.Draw(o); d.text((14,12),title,font=F(26),fill=(255,255,255)); y=58
    for r,h in zip(rows,hh):
        x=gap
        for i,t in r: o.paste(i,(x,y)); d.text((x+6,y+i.height+4),t,font=F(19),fill=(225,225,225)); x+=i.width+gap
        y+=h+gap
    o.save(out); print(out,o.size)
yt=O('参考/yt_成品手.jpg').convert('RGB'); wuwa=yt.crop((130,190,760,560)).rotate(90,expand=True); real=O('参考/真手_掌心放松.png').convert('RGB').rotate(52,expand=True,fillcolor=(222,218,214)).crop((430,120,1230,1230)); obl=O('参考/X光_斜.png')
PH=O('参考/真人照片.jpg').convert('RGB'); ph=lambda a,b,c,d,r=0:PH.crop((a,b,c,d)).rotate(r,expand=True,fillcolor=(150,150,150))
n=['手背','掌心','拇指侧','小指侧','指尖朝前','手背半侧','掌心半侧','掌心半侧（小指侧）','手背半侧（小指侧）','虎口']; ref=[(rc(0,0),'提炼版'),(rc(1,0),'提炼版'),(rc(2,0,1),'提炼版，左右翻'),(rc(3,0),'提炼版'),(rc(4,0,1),'提炼版，左右翻'),(rc(0,1),'提炼版'),(rc(1,1,1),'提炼版，左右翻'),(real,'真手照片'),(ph(1920,0,2560,520,60),'真人照片'),(wuwa,'视频里的游戏成品手')]
def pair(i): a=O(f'tmp/灰_{i}.png').convert('RGB'); b=fit(ref[i][0],330,a.height); o=Image.new('RGB',(a.width+334,a.height),BG); o.paste(a,(0,0)); o.paste(b,(a.width+4,0)); return o,f'{n[i]}　右：{ref[i][1]}'
C=[pair(i) for i in range(10)]; big=[(fit(O(f'tmp/灰_{i}.png'),774,540),t) for i,t in((10,'指尖和指甲近看'),(11,'拇指近看'))]
big_=lambda i:fit(O(f'tmp/大_{i}.png'),620,709); A3=O('G:/Firelily_game/assets/ref/03_door_key.webp').convert('RGB').crop((383,383,433,440)); w_=O('G:/Firelily_game/assets/ref/02_box_letter.png').convert('RGBA'); q_=Image.new('RGBA',w_.size,(200,203,206,255)); q_.alpha_composite(w_); q_=q_.convert('RGB')
sheet([[(big_(0),'放松，手背'),(fit(rc(0,0),500,709),'提炼版'),(fit(A3,620,709),'原图 03 举着的手（原图只有几十像素）')],[(big_(1),'放松，小指侧'),(fit(rc(3,0),500,709),'提炼版，小指侧'),(fit(ph(1280,520,1280,520) if 0 else ph(640,520,1280,1040),620,709),'真人照片，侧面')],[(big_(2),'放松，拇指侧'),(fit(ph(640,0,1280,520,78),500,709),'真人照片，转成指尖朝上'),(fit(q_.crop((140,300,215,385)),620,709),'原图 02 捏信封的手')],[(big_(3),'放松，手背半侧'),(fit(ph(1920,0,2560,520),500,709),'真人照片'),(fit(q_.crop((385,428,470,492)),620,709),'原图 02 搭箱沿的手')]],'out/手_并排.png','放松姿势，和提炼版、真人、原图里她的手并排')
sheet([C[0:4],C[4:8],C[8:10]+big],'out/手_灰模.png','灰模：不上色、不画线')
b=lambda k,w=470:fit(O(f'tmp/骨_{k}.png'),w,640,(26,26,28))
sheet([[(fit(O('参考/X光_正.png'),450,640,(20,20,20)),'左手 X 光（维基共享）'),(b('平背'),'同样张开的骨架，手背'),(fit(O('参考/格氏219.png').rotate(180),500,640,(255,255,255)),'格氏解剖图 219，掌面（倒过来放）'),(b('平掌'),'骨架，掌面')],[(fit(O('参考/X光_侧.png'),240,640,(20,20,20)),'X 光侧位'),(b('静侧',420),'放松姿势，侧面'),(b('叠背',400),'皮肤里的骨头：手背'),(b('叠侧',400),'拇指侧'),(b('叠尖',400),'指尖朝前')]],'out/手_骨架.png','骨架：长度和关节位置逐点读自 X 光')
sheet([[(O(f'tmp/线_{i}.png').convert('RGB'),t) for i,t in((0,'手背'),(1,'掌心'),(2,'拇指侧'),(3,'手背半侧'))],[(O(f'tmp/线_{i}.png').convert('RGB'),t) for i,t in((4,'手指：关节三圈、方格收口'),(5,'虎口和大鱼际的圈'),(6,'指蹼'),(7,'指尖和甲面'))]],'out/手_线框.png','线框：1339 面，全四边（含埋在肉里的甲底 80 面）')
sheet([[(O(f'tmp/弯_{k}_{i}.png').convert('RGB'),(k+' ' if i==0 else '')+t) for i,t in enumerate(('手背','掌心','拇指侧','掌心半侧','指尖朝前'))] for k in('握拳','捏','张开','扶边')],'out/手_试弯.png','试弯：只用骨骼权重，没加修形')
sheet([[(O(f'tmp/比_{i}.png').convert('RGB'),t) for i,t in enumerate(('正','半侧','侧'))]],'out/手_比例.png','')
top=[(O(f'tmp/比_{i}.png').convert('RGB'),t) for i,t in enumerate(('正面（代用短袖短裤）','半侧','侧面'))]; col=[(O(f'tmp/比_近{i}.png').convert('RGB'),t) for i,t in enumerate(('前臂和手，正面','侧面','拇指侧'))]
sheet([top,col+[(fit(O('tmp/比_脸.png'),600,670),'手和脸放在同一比例')]],'out/手_比例.png','比例：伸直手长 146 毫米，掌宽约 60，腕 40 × 30，装在重塑后的身体上')
sheet([[(O('tmp/色.png').convert('RGB'),'')]],'out/手_上色.png','上色：红晕、细线、甲面')
