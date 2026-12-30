from PIL import Image,ImageDraw,ImageFont
O=lambda p:Image.open(p).convert('RGB'); ft=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',34)
def top(im,t): o=Image.new('RGB',(im.width,im.height+56),'#000'); o.paste(im,(0,56)); ImageDraw.Draw(o).text((10,4),t,font=ft,fill='#fff'); return o
L=[top(O('tmp/直_前侧.png'),'改前 侧面'),top(O('tmp/直_后侧.png'),'改后 侧面'),top(O('tmp/直_前半.png').crop((0,0,620,1320)),'改前 半侧'),top(O('tmp/直_后半.png'),'改后 半侧 / 背半侧 / 正')]
o=Image.new('RGB',(sum(i.width for i in L)+30,1376),'#000'); x=0
for i in L: o.paste(i,(x,0)); x+=i.width+10
o.save('out/6_侧面调直.png')
