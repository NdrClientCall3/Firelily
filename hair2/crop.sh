/d/apps/freecad/bin/python.exe -c "
import sys;from PIL import Image
a=sys.argv;im=Image.open(a[1]);b=list(map(int,a[2:6]));k=float(a[6]);c=im.crop((b[0],b[1],b[0]+b[2],b[1]+b[3]));c.resize((int(b[2]*k),int(b[3]*k)),Image.LANCZOS).save(a[7])" "$@"
