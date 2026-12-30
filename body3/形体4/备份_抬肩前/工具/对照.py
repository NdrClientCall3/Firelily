# python 对照.py 五角度.png 输出.png [高]：和参考五张同大小左右并排
import sys; from PIL import Image,ImageDraw,ImageFont
R=__file__.replace('\\','/').rsplit('/',2)[0]+'/参考/参考_'; a=Image.open(sys.argv[1]).convert('RGB'); n=5; w=a.width//n; H=a.height; F=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',24); names=['正','前半侧','侧','后半侧','背']; T=[]
crop=[float(v) for v in sys.argv[3].split(',')] if len(sys.argv)>3 else None
for i,k in enumerate(names):
    r=Image.open(R+k+'.png').convert('RGB'); r=r.resize((round(r.width*H/r.height),H),Image.LANCZOS); m=a.crop((i*w,0,i*w+w,H)); L=[r,m]
    if crop: L=[x.crop((0,int(H*(1.6245-crop[1])/1.6621),x.width,int(H*(1.6245-crop[0])/1.6621))) for x in L]
    c=Image.new('RGB',(L[0].width+w+6,L[0].height+36),(245,245,245)); c.paste(L[0],(0,36)); c.paste(L[1],(L[0].width+2,36)); d=ImageDraw.Draw(c); d.text((8,2),'参考 '+k,font=F,fill=(30,30,30)); d.text((L[0].width+10,2),'现在',font=F,fill=(30,30,30)); T.append(c)
O=Image.new('RGB',(sum(c.width for c in T)+4*14,T[0].height),(245,245,245)); x=0
for c in T: O.paste(c,(x,0)); x+=c.width+14
O.save(sys.argv[2])
