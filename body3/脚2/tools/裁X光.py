from PIL import Image,ImageDraw
im=Image.open('X光大图.jpg').convert('RGB'); print(im.size)
for nm,b in(('侧',(0,20,1200,621)),('顶',(1200,20,1760,1300))):
    a=im.crop(b).copy(); d=ImageDraw.Draw(a)
    a=a.point(lambda v:min(255,int((v/255)**.6*255))); d=ImageDraw.Draw(a)
    for x in range(0,a.width,100): d.line((x,0,x,a.height),fill=(200,60,0)); d.text((x+2,2),str(x),fill=(255,255,0))
    for y in range(0,a.height,100): d.line((0,y,a.width,y),fill=(200,60,0)); d.text((2,y+2),str(y),fill=(255,255,0))
    a.save(f'../steps/X_{nm}.jpg')
