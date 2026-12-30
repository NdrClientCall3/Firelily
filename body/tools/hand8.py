import sys
from PIL import Image,ImageOps
R=Image.open('../refs/身体/手.jpg').convert('RGB'); C=[(200,225),(605,225),(1000,225),(1405,225),(200,690),(595,675),(1000,675),(1405,675)]; w,h=384,413
O=Image.new('RGB',(4*400,4*430),(255,255,255))
for i,(x,y) in enumerate(C):
    a=R.crop((x-192,y-206,x+192,y+207)); b=Image.open(f'tmp/h_{i}.png').convert('RGB').resize((w,h),3)
    if i in(2,3,4,6): b=ImageOps.mirror(b)
    c,r=i%4,i//4; O.paste(a,(c*400,r*860)); O.paste(b,(c*400,r*860+430))
O.save(sys.argv[1])
