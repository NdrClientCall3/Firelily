import sys
from PIL import Image
p,o,x0,y0,x1,y1,k=sys.argv[1:8]; im=Image.open(p).convert('RGB').crop(tuple(int(float(v)) for v in(x0,y0,x1,y1))); im.resize((int(im.width*float(k)),int(im.height*float(k))),3).save(o)
