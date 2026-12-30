# 转一圈 12 角度 × 平视/俯25/仰10
cd /g/Firelily_game/model3d/hair; B=/g/Firelily_game/model3d/hair/tools/bl1.sh
for p in 0 25 -10; do v=""; for y in 0 30 60 90 120 150 180 210 240 270 300 330; do v="$v,y${y}_$p"; done
$B -b ${2:-tmp/w.blend} --python tools/toon.py -- tmp/r ${v:1} ${1:-.8} 1.1 E6E6E6 2>&1 | grep -iE "error|line " & done; wait
/d/apps/freecad/bin/python.exe - <<'P'
import sys; sys.path.insert(0,'tools')
from sheet import *
col([row([Image.open('tmp/r_y%d_%d.png'%(y,p)).convert('RGB') for y in range(0,360,30)]) for p in(0,25,-10)]).save('tmp/round.png')
P
