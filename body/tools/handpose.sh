cd "$(dirname "$0")/.."; export PYTHONUTF8=1; P=D:/apps/freecad/bin/python.exe; $P tools/handpose.py || exit 1
for k in 0 1; do D:/apps/blender/blender.exe -b --factory-startup --python tools/rposes.py -- tmp/hp.npz tmp/hp$k.json 2>&1 | grep -iE "error|Traceback|line " & done; wait
$P - "$1" <<'E2'
import sys
from PIL import Image,ImageDraw,ImageFont
sys.path.insert(0,'tools'); N=['自然垂手','张开','半握','握拳','捏合','比食指']; F=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',26); s=360
O=Image.new('RGB',(2*(3*s+14),3*(s+38)),(250,250,250)); d=ImageDraw.Draw(O)
for i,n in enumerate(N):
    x,y=(i%2)*(3*s+14),(i//2)*(s+38); d.text((x+6,y+2),n+'：手背、掌心、拇指侧',(0,0,0),F)
    for k in range(3): O.paste(Image.open(f'tmp/hp_{n}_{k}.png').resize((s,s),3),(x+k*s,y+36))
O.save(sys.argv[1])
E2
