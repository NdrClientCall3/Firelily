# big.sh 视角,.. 输出 列数：放大看
cd /g/Firelily_game/model3d/hair; B=/d/apps/blender/blender.exe
$B -b tmp/w.blend --python tools/toon.py -- tmp/b $1 1.7 1.1 E6E6E6 2>&1 | grep -iE "error|line "
/d/apps/freecad/bin/python.exe - $1 $2 ${3:-3} <<'P'
import sys; sys.path.insert(0,'tools')
from sheet import *
v=sys.argv[1].split(','); n=int(sys.argv[3]); I=[Image.open('tmp/b_%s.png'%x).convert('RGB') for x in v]
col([row(I[i:i+n]) for i in range(0,len(I),n)]).save(sys.argv[2])
P
