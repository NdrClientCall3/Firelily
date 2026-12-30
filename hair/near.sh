# near.sh 输出 视角..：近景上色
cd /g/Firelily_game/model3d/hair; B=/d/apps/blender/blender.exe; o=$1; v=$2; S=${3:-tmp/w.blend}
$B -b $S --python tools/toon.py -- tmp/n $v 3 1.0 E6E6E6 2>&1 | grep -iE "error|line "
/d/apps/freecad/bin/python.exe - $v $o <<'P'
import sys; sys.path.insert(0,'tools')
from sheet import *
I=[Image.open('tmp/n_%s.png'%x).convert('RGB') for x in sys.argv[1].split(',')]; col([row(I[i:i+3],4) for i in range(0,len(I),3)],4).save(sys.argv[2])
P
