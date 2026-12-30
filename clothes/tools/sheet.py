# 拼图：python sheet.py 输出 高 "标题=图[@x,y,w,h]" ... （/ 换行）
import sys
from PIL import Image,ImageDraw,ImageFont
Fo=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',22); out,H=sys.argv[1],int(sys.argv[2]); rows=[[]]
for a in sys.argv[3:]:
    if a=='NL': rows.append([]); continue
    t,p=a.split('=',1); box=None
    if '@' in p: p,b=p.split('@'); box=list(map(float,b.split(',')))
    i=Image.open(p); 
    if i.mode in('RGBA','LA','P'): i=i.convert('RGBA'); g=Image.new('RGBA',i.size,(150,150,150,255)); g.alpha_composite(i); i=g
    i=i.convert('RGB')
    if box: x,y,w,h=box; i=i.crop((int(x),int(y),int(x+w),int(y+h)))
    rows[-1].append((t,i.resize((max(1,round(i.width*H/i.height)),H),Image.LANCZOS)))
W=max(sum(i.width+6 for _,i in r) for r in rows); O=Image.new('RGB',(W,(H+34)*len(rows)),(250,250,250)); d=ImageDraw.Draw(O)
for k,r in enumerate(rows):
    x=0
    for t,i in r: O.paste(i,(x,k*(H+34)+34)); d.text((x+6,k*(H+34)+3),t,(0,0,0),Fo); x+=i.width+6
O.save(out)
