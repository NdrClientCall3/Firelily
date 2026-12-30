import json,sys
from PIL import Image,ImageDraw,ImageFont
N=json.load(open('tmp/bend_names.json',encoding='utf8')); F=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',24); s=int(sys.argv[2]) if len(sys.argv)>2 else 260; c=2
O=Image.new('RGB',(c*(3*s+12),-(-len(N)//c)*(s+34)),(250,250,250)); d=ImageDraw.Draw(O)
for i,n in enumerate(N):
    x,y=(i%c)*(3*s+12),(i//c)*(s+34); d.text((x+6,y+2),n+' 度' if n[-1].isdigit() else n,(0,0,0),F)
    for k in range(3): O.paste(Image.open(f'tmp/b_{n}_{k}.png').resize((s,s),3),(x+k*s,y+32))
O.save(sys.argv[1])
