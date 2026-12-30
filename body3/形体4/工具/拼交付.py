import sys; from PIL import Image,ImageDraw,ImageFont
R=__file__.replace('\\','/').rsplit('/',2)[0]+'/'; T=R+'tmp/'; O=R+'out/'; N=sys.argv[1]; F=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',26); o=lambda f:Image.open(T+f).convert('RGB')
def cap(im,t,h=44): r=Image.new('RGB',(im.width,im.height+h),(245,245,245)); r.paste(im,(0,h)); ImageDraw.Draw(r).text((14,5),t,font=F,fill=(30,30,30)); return r
def V(L):
    w=max(i.width for i in L); r=Image.new('RGB',(w,sum(i.height for i in L)),(245,245,245)); y=0
    for i in L: r.paste(i,(0,y)); y+=i.height
    return r
a,b=o(N+'_对照.png'),o(N+'_对照近.png'); V([cap(a,'五个角度，同大小：每组左边参考、右边现在（现在的上衣短裤是代用的）'),cap(b,'躯干放近')]).save(O+'1_五角度对照参考.png')
cap(o(N+'_灰.png'),'侧光灰模，套代用衣服：背、侧、后半侧、前半侧').save(O+'3_背面和侧面灰模.png'); cap(o(N+'_线.png'),'线框，只为检查走线').save(O+'3_线框_检查走线.png')
cap(o('坐对照.png'),'坐姿：和参考同角度、同大小，镜头平视').save(O+'6_坐姿对照参考.png')
V([cap(o(f'p{k}.png'),t) for k,t in((1,'安静站着'),(2,'重心在她的左腿，右脚松开半步'),(3,'重心在右腿，头微侧，一只手在身前'),('弯','弯腰'),('坐','坐着'))]).save(O+'4_站姿弯腰坐.png')
