# 洋红底近看：pink.sh 视角,..
cd /g/Firelily_game/model3d/hair; /d/apps/blender/blender.exe -b tmp/w.blend --python tools/toon.py -- tmp/z $1 1.5 1.1 FF00FF 2>&1 | grep -iE "error|line "; /d/apps/freecad/bin/python.exe - $1 <<'P'
import sys; sys.path.insert(0,'tools')
from sheet import *
I=[lab(Image.open('tmp/z_%s.png'%x).convert('RGB').crop((0,180,720,690)),x,26) for x in sys.argv[1].split(',')]
col([row(I[i:i+4],4) for i in range(0,len(I),4)],4).save('tmp/z.png')
P
