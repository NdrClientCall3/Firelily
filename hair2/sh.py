import sys; from PIL import Image
f,x,y,w,h,o=sys.argv[1:7]; im=Image.open(f).crop((int(x),int(y),int(x)+int(w),int(y)+int(h))); im.save(o)
