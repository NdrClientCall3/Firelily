import sys; sys.path.insert(0,'steps'); from compose import *
W=3360; six=['正','侧','背','半侧','背半侧']; R=[]
def g(n): i=Image.open(T+'D_%s.png'%n).convert('RGBA'); b=Image.new('RGBA',i.size,BG+(255,)); b.alpha_composite(i); return b.convert('RGB')
tn=lambda n:Image.open(T+'Dt_%s.png'%n).convert('RGB')
def row(L,h=None):
    k=W/sum(i.width for i,_ in L); h=round(max(i.height for i,_ in L)*k); o=Image.new('RGB',(W,h),(30,30,30)); x=0
    for i,t in L: q=i.resize((round(i.width*k),round(i.height*k)),1); o.paste(lab(q,t),(x,0)); x+=q.width
    return o
R+=[row([(tn(n),'上色 '+n) for n in six]),row([(g('灰 '+n),'灰模 '+n) for n in six]),row([(g('线 '+n),'线框 '+n) for n in six]),row([(tn('底'),'上色 底'),(g('灰 底'),'灰模 底'),(g('线 底'),'线框 底')])]
A=Image.open('G:/Firelily_game/assets/ref/03_door_key.webp').convert('RGB'); k=700/329.4; a=A.resize((round(A.width*k),round(A.height*k)),1); w,h=tn('03').size; cx,fy=496*k,821*k; top=fy-(.80+.83)*700; r03=a.crop((round(cx-w/2),round(top),round(cx+w/2),round(top)+h))
Bz=Image.open('G:/Firelily_game/assets/ref/02_box_letter.png').convert('RGBA'); q=Image.new('RGBA',Bz.size,(185,190,194,255)); q.alpha_composite(Bz); k=1400/711.7; a=q.convert('RGB').resize((round(Bz.width*k),round(Bz.height*k)),1); w2,h2=tn('02').size; top=(42+(1.6-1.62)*711.7)*k; r02=a.crop((round(364*k-w2/2),round(top),round(364*k+w2/2),round(top)+h2))
def rule(im,z1,pp,zs):
    d=ImageDraw.Draw(im)
    for z in zs: y=(z1-z)*pp; d.line((0,y,im.width,y),fill=(70,120,230)); d.text((im.width-62,y-24),'%.1f'%z,font=F,fill=(70,120,230))
    return im
H=h2; f=lambda i:i.resize((round(i.width*H/i.height),H),1); zs=[0,.2,.4,.6,.8,1.,1.2,1.4,1.6]
R.append(row([(f(rule(r03,1.63,700,zs)),'原图 03'),(f(rule(tn('03'),1.63,700,zs)),'我，同角度同身高（手臂是 A 字，没穿衣服）'),(rule(r02,1.62,1400,(1.,1.1,1.2,1.3,1.4,1.5,1.6)),'原图 02 上半身'),(rule(tn('02'),1.62,1400,(1.,1.1,1.2,1.3,1.4,1.5,1.6)),'我，同身高')]))
c=['手','脚','膝','肘','肩']; R+=[row([(fit(tn(n),720,560),'近景 '+n) for n in c]),row([(fit(g('灰 '+n),720,560),'灰模 '+n) for n in c])]
L=open('tmp_a/D_width.txt',encoding='utf8').read().splitlines(); f2=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',26); body=[l for l in L if l[:2] in('0.','1.')]; o=Image.new('RGB',(W,60+36*((len(body)+3)//3+2)),(245,245,243)); d=ImageDraw.Draw(o); d.text((20,10),'逐高度宽度（毫米）：高度  部位  宽 目标 / 细分后 / 差%    厚 目标 / 细分后 / 差%        '+L[-1],font=f2,fill=(30,30,30)); n=(len(body)+2)//3
for i,l in enumerate(body): p=l.replace('|',' ').split(); d.text((20+i//n*1110,60+i%n*36),'z %s  %s   %s / %s / %s     %s / %s / %s'%tuple(p),font=f2,fill=(190,40,30) if max(abs(float(p[4])),abs(float(p[7])))>3 else (30,30,30))
R.append(o); o=Image.new('RGB',(W,sum(r.height for r in R)+10*len(R)),(20,20,20)); y=0
for r in R: o.paste(r,(0,y)); y+=r.height+10
o.save('out/D_对照.png'); print(o.size); o.resize((o.width//2,o.height//2),1).crop((0,sum(r.height+10 for r in R[:4])//2,W//2,o.height//2)).save('tmp_a/d_low.png')
