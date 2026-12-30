# 拼.py 输出 列数 图1 图2 ...
import sys; from PIL import Image
I=[Image.open(f).convert('RGB') for f in sys.argv[3:]]; c=int(sys.argv[2]); w=max(i.width for i in I); h=max(i.height for i in I); o=Image.new('RGB',(w*c,h*((len(I)+c-1)//c)),(60,60,60))
for k,i in enumerate(I): o.paste(i,(k%c*w,k//c*h))
o.save(sys.argv[1])
