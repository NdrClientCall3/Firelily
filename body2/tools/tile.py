# 抠教程格子：tile.py 图 列数 行高 输出 每行几格 序号...
import sys; from PIL import Image
f,cols,w,h,out,nc=sys.argv[1],*map(int,sys.argv[2:5]),sys.argv[5],int(sys.argv[6]); I=Image.open(f); T=[int(x) for x in sys.argv[7:]]
k=2; o=Image.new('RGB',(nc*w*k,(len(T)+nc-1)//nc*h*k))
for i,t in enumerate(T): o.paste(I.crop((t%cols*w,t//cols*h,t%cols*w+w,t//cols*h+h)).resize((w*k,h*k),3),(i%nc*w*k,i//nc*h*k))
o.save(out)
