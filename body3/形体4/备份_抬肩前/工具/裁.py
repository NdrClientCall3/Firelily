import sys; from PIL import Image
a=Image.open(sys.argv[1]); w=(a.width+14)/5
a.crop((0,0,round(3*w),a.height)).save(sys.argv[1][:-4]+'_1.png'); a.crop((round(2*w),0,a.width,a.height)).save(sys.argv[1][:-4]+'_2.png')
