cd "$(dirname "$0")/.."; export PYTHONUTF8=1; P=D:/apps/freecad/bin/python.exe; $P tools/near.py; D:/apps/blender/blender.exe -b --factory-startup --python tools/rposes.py -- tmp/near.npz tmp/near.json 2>&1 | grep -iE "error|Traceback|line "
$P - "$1" <<'E2'
import sys
from PIL import Image,ImageDraw,ImageFont
F=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',28); N=['指尖','指节','指缝','虎口','掌心','拇指']; O=Image.new('RGB',(3*560,2*600),(250,250,250)); d=ImageDraw.Draw(O)
for i,n in enumerate(N): x,y=i%3*560,i//3*600; d.text((x+8,y+2),n,(0,0,0),F); O.paste(Image.open(f'tmp/n_{n}.png'),(x,y+40))
O.save(sys.argv[1])
E2
