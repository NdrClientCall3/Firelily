import sys; sys.path.insert(0,'steps'); from compose import *
import numpy as np
im=lambda st,n,b=None:own(st,n,b); rows=[]
for st,t in(('A低','低面 + 线'),('A细','细分两档灰模'),('A细线','细分两档 + 控制线')): rows.append([lab(im(st,n),n+' '+t) for n in('正','侧','背','半侧')])
W=sum(i.width for i in rows[0]); h=rows[0][0].height
bt=[lab(im(st,'底'),'底 '+t) for st,t in(('A低','低面'),('A细','灰模'),('A细线','控制线'))]; bs=[b.resize((W//3,int(b.height*W/3/b.width)),1) for b in bt]
R=Image.open(MD.replace('model3d/','')+'assets/ref/03_door_key.webp').convert('RGB'); k=700*1.6/527; hh=int(1.66*700); cx,foot=497,821; y0=foot-(.80-(.80-.83))*0 ; 
wu=W//3; r=R.resize((int(R.width*k),int(R.height*k)),1); fy=hh-int(.03*700); ref=r.crop((int(cx*k-wu/2),int(foot*k)-fy,int(cx*k+wu/2),int(foot*k)-fy+hh))
row=[lab(ref,'原图 03')]+[lab((lambda q:q.crop(((q.width-wu)//2,0,(q.width-wu)//2+wu,q.height)))(im('A03',n)),t) for n,t in(('低','低面，同角度同身高'),('细','细分，同角度同身高'))]
d=[ImageDraw.Draw(q) for q in row]
for q in row:
    D=ImageDraw.Draw(q)
    for z in(0,.4,.8,1.2,1.6): y=fy-z*700; D.line((0,y,q.width,y),fill=(120,160,255)); D.text((4,y-22),'%.1f'%z,font=F,fill=(120,160,255))
o=Image.new('RGB',(W,3*h+bs[0].height+hh),(30,30,30)); y=0
for rr in rows:
    x=0
    for i in rr: o.paste(i,(x,y)); x+=i.width
    y+=h
for i,q in enumerate(bs): o.paste(q,(i*(W//3),y))
y+=bs[0].height
for i,q in enumerate(row): o.paste(q,(i*wu,y))
o.save('out/A_对照.png'); print(o.size)
