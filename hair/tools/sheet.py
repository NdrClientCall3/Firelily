import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from PIL import Image,ImageDraw,ImageFont
import hv
def ref(v,k):
    c=hv.CAM[v]; x,y=c['box']; w,h=c['wh']; im=Image.open(c['img'])
    if im.mode!='RGB':
        im=im.convert('RGBA'); bg=Image.new('RGBA',im.size,(235,235,235,255)); im=Image.alpha_composite(bg,im).convert('RGB')
    return im.crop((x,y,x+w,y+h)).resize((int(w*k),int(h*k)),Image.LANCZOS)
def row(ims,gap=0):
    W=sum(i.width for i in ims)+gap*(len(ims)-1); H=max(i.height for i in ims); o=Image.new('RGB',(W,H),(170,170,170)); x=0
    for i in ims: o.paste(i,(x,0)); x+=i.width+gap
    return o
def col(ims,gap=0):
    W=max(i.width for i in ims); H=sum(i.height for i in ims)+gap*(len(ims)-1); o=Image.new('RGB',(W,H),(170,170,170)); y=0
    for i in ims: o.paste(i,(0,y)); y+=i.height+gap
    return o
def lab(im,t,sz=20):
    d=ImageDraw.Draw(im); f=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',sz); d.text((6,4),t,fill=(20,20,20),font=f,stroke_width=2,stroke_fill=(255,255,255)); return im
