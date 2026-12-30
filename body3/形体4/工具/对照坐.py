# python 对照坐.py 坐姿四角度.png 输出.png：和 坐姿_提炼版 同角度、同大小左右并排（按头顶到脚底对齐）
import sys; from PIL import Image,ImageDraw,ImageFont
R=Image.open(__file__.replace('\\','/').rsplit('/',4)[0]+'/refs/身体/坐姿_提炼版.jpg').convert('RGB'); a=Image.open(sys.argv[1]).convert('RGB'); w=a.width//4; H=a.height; F=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',24)
k=H/1.35*1.222/741; r=R.resize((round(R.width*k),round(R.height*k)),Image.LANCZOS); dy=round(H*1.30/1.35-818*k); X=[(15,405),(425,795),(825,1210),(1270,1540)]; C=[]
for i,((x0,x1),n) in enumerate(zip(X,('侧','前半侧','后半侧','正'))):
    p=Image.new('RGB',(round((x1-x0)*k),H),(172,172,172)); p.paste(r.crop((round(x0*k),0,round(x1*k),r.height)),(0,dy)); m=a.crop((i*w,0,i*w+w,H)); c=Image.new('RGB',(p.width+w+3,H+36),(245,245,245)); c.paste(p,(0,36)); c.paste(m,(p.width+3,36)); d=ImageDraw.Draw(c); d.text((8,2),'参考 '+n,font=F,fill=(30,30,30)); d.text((p.width+10,2),'现在',font=F,fill=(30,30,30)); C.append(c)
O=Image.new('RGB',(max(C[0].width+C[1].width,C[2].width+C[3].width)+14,2*(H+44)),(245,245,245)); O.paste(C[0],(0,0)); O.paste(C[1],(C[0].width+14,0)); O.paste(C[2],(0,H+44)); O.paste(C[3],(C[2].width+14,H+44)); O.save(sys.argv[2])
