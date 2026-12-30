import sys; from PIL import Image,ImageDraw,ImageFont
T='../tmp/'; O='../out/'; N=sys.argv[1]; F=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',26); o=lambda f:Image.open(f).convert('RGB')
def cap(im,t,h=44): r=Image.new('RGB',(im.width,im.height+h),(245,245,245)); r.paste(im,(0,h)); ImageDraw.Draw(r).text((14,5),t,font=F,fill=(30,30,30)); return r
def V(L): w=max(i.width for i in L); r=Image.new('RGB',(w,sum(i.height for i in L)),(245,245,245)); y=0
def V(L):
    w=max(i.width for i in L); r=Image.new('RGB',(w,sum(i.height for i in L)),(245,245,245)); y=0
    for i in L: r.paste(i,(0,y)); y+=i.height
    return r
def H(L):
    r=Image.new('RGB',(sum(i.width for i in L),max(i.height for i in L)),(245,245,245)); x=0
    for i in L: r.paste(i,(x,0)); x+=i.width
    return r
fit=lambda i,h:i.resize((round(i.width*h/i.height),h),Image.LANCZOS)
cap(o(T+'o1.png'),'整体：八个方向，戴头发、套代用衣服。手脚是占位').save(O+'1_整体.png')
b,a=cap(o(T+'o2_起点f.png'),'之前（起点，同一套代衣，同样的裁口高度）'),cap(o(T+f'o2_{N}.png'),'现在')
r3=o('G:/Firelily_game/assets/ref/03_door_key.webp').crop((370,270,650,840)); tl=o('G:/Firelily_game/model3d/refs/身体/身体_比例_提炼版.jpg'); L=V([b,a]); side=V([cap(fit(r3,900),'原图 03'),cap(tl.resize((round(tl.width*.62),round(tl.height*.62)),Image.LANCZOS),'提炼版')]); H([L,side]).save(O+'2_前后对比.png')
V([cap(o(T+f'p{k}.png'),t) for k,t in((1,'安静站着'),(2,'重心在她的左腿，右脚松开半步'),(3,'重心在右腿，头微侧，一只手在身前'))]).save(O+'3_自然站姿.png')
V([cap(o(T+'o4a.png'),'线框（控制网，深色是素布面 form）'),cap(Image.blend(o(T+'o4b.png'),o(T+'o4c.png'),.62),'骨架')]).save(O+'4_线框和骨架.png')
V([cap(H([o(T+'o5a.png'),o(T+'o5b.png')]),'左臂：正、背、侧（手是占位，已放大到 146 毫米）'),cap(o(T+'o5c.png'),'腿：正、半侧、侧、背（脚是占位）')]).save(O+'5_四肢近景.png')
