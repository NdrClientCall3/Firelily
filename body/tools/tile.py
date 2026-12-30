import sys
from PIL import Image
o,c,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); I=[Image.open(p).convert('RGB') for p in sys.argv[4:]]; h=int(I[0].height*w/I[0].width)
O=Image.new('RGB',(c*w,-(-len(I)//c)*h),(255,255,255)); [O.paste(i.resize((w,int(i.height*w/i.width)),3),((k%c)*w,(k//c)*h)) for k,i in enumerate(I)]; O.save(o)
