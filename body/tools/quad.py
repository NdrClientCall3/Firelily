import sys
from PIL import Image
b=[int(v) for v in sys.argv[1].split(',')]; T=sys.argv[2] if len(sys.argv)>2 else 's'
I=[Image.open(f'tmp/v{T}_{v}.png').crop(b).resize((780,860)) for v in 'fqsb']
o=Image.new('RGB',(1560,1720)); [o.paste(im,((i%2)*780,(i//2)*860)) for i,im in enumerate(I)]; o.save('tmp/z.png')
