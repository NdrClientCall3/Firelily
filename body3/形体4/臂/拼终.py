from PIL import Image,ImageDraw,ImageFont
F=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',26); T=lambda i,t:(lambda o:(o.paste(i,(0,40)),ImageDraw.Draw(o).text((8,3),t,font=F,fill=(30,30,30)),o)[2])(Image.new('RGB',(i.width,i.height+40),(245,245,245)))
R=Image.open('G:/Firelily_game/assets/ref/03_door_key.webp').convert('RGB'); H=760; fit=lambda i:i.resize((round(i.width*H/i.height),H),Image.LANCZOS)
g=lambda d,f:Image.open(f'{d}/tmp/g_{"旧" if d=="绑旧" else "新"}_{f}.png').convert('RGB')
def row(L):
    o=Image.new('RGB',(sum(i.width for i in L)+10*(len(L)-1),max(i.height for i in L)),(245,245,245)); x=0
    for i in L: o.paste(i,(x,0)); x+=i.width+10
    return o
cr=lambda i,b:fit(i.crop(tuple(round(v*s) for v,s in zip(b,(i.width,i.height)*2))))
r1=row([T(fit(R.crop((500,380,610,610))),'原图 03 垂臂')]+[T(cr(g(d,f'垂{k}'),b),n+t) for k,t,b in((0,'正面',(.40,.10,1,1)),(1,'侧面',(.1,.10,.75,1))) for d,n in(('绑旧','改前 '),('绑','改后 '))])
r2=row([T(fit(R.crop((375,360,475,500))),'原图 03 抬手')]+[T(cr(g(d,f'挥{k}'),b),n+t) for k,t,b in((0,'挥手',(.38,.05,.87,.70)),) for d,n in(('绑旧','改前 '),('绑','改后 '))]+[T(cr(g(d,'弯901'),(.0,.30,.75,.90)),n+'弯肘 90') for d,n in(('绑旧','改前 '),('绑','改后 '))])
r3=row([T(cr(g(d,'弯900'),(0,.35,.85,.80)),n+'弯肘 90 侧面') for d,n in(('绑旧','改前 '),('绑','改后 '))]); v=row([T(row([Image.open(f'v_{i+4*j}.png').convert('RGB').resize((228,760)) for i in range(4)]),n) for j,n in((0,'改前 灰模（正、半侧、侧、背）'),(1,'改后'))])
L=[r1,r2,r3,v]; o=Image.new('RGB',(max(i.width for i in L),sum(i.height+10 for i in L)),(245,245,245)); y=0
for i in L: o.paste(i,(0,y)); y+=i.height+10
o.save('../out/7_手臂_对照原图03.png'); print(o.size)
