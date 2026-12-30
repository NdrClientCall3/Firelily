# 摆动检查图；参数：源 blend。第三排是耳后近景（她左侧），另存 右侧近景
cd /g/Firelily_game/model3d/hair; export PYTHONUTF8=1; B=/g/Firelily_game/model3d/hair/tools/bl1.sh; S=${1:-tmp/w.blend}
$B -b $S --python tools/sway.py 2>&1 | grep -E "CHK|Error|line "
for k in 0 L R W N; do f=tmp/sway_$k.blend; v=w0,w90; [ $k = 0 ] && f=$S; [ $k = N ] && v=n0,n90
( $B -b $f --python tools/toon.py -- tmp/sw_$k $v 1.5 1.1 E6E6E6; $B -b $f --python tools/toon.py -- tmp/sw_$k e300_0,e60_0 3.4615385 1.0 E6E6E6 ) 2>&1 | grep -iE "error|line " & done; wait
/d/apps/freecad/bin/python.exe - <<'P'
import sys; sys.path.insert(0,'tools')
from sheet import *
C=[('0','静止','w0','w90'),('L','头向她左边急转','w0','w90'),('R','头向她右边急转','w0','w90'),('N','低头','n0','n90'),('W','风从她左侧吹','w0','w90')]
O=lambda k,v:Image.open('tmp/sw_%s_%s.png'%(k,v)).convert('RGB')
row([col([lab(O(k,a),t,24),O(k,b),lab(O(k,'e300_0'),'耳后近景 她左侧',24),lab(O(k,'e60_0'),'耳后近景 她右侧',24)],4) for k,t,a,b in C],6).save('out/摆动检查.png')
P
