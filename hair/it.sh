# 一轮：生成、建、切片、导出、网页出图。it.sh 编号
cd /g/Firelily_game/model3d/hair; export PYTHONUTF8=1 PYTHONIOENCODING=utf8; B=/d/apps/blender/blender.exe; P=/d/apps/freecad/bin/python.exe
$P tools/gen.py 9 || exit 1
($P tools/slices.py tmp/sl$1.png) &
$B -b ../head/火莉莉_头.blend --python tools/build.py -- tmp/strands.pkl tmp/w.blend 2>&1 | grep -iE "error|line "
($B -b tmp/w.blend --python tools/check.py; $B -b tmp/w.blend --python tools/bandchk.py) 2>&1 | grep -E "CHK|Error" &
cp bones.json tmp/web/models/bones.json; HAIR_BLEND=G:/Firelily_game/model3d/hair/tmp/w.blend $B -b --factory-startup --python tmp/web/tools/export.py -- high 2>&1 | grep -iE "error|line "
node tmp/web/tools/drape.mjs tmp/d$1.png "0/0,20/0,-20/0,-31/7,60/0,-60/0,90/0,-90/0,-120/0,120/0,180/0,-150/0,0/25,-31/25,-90/25,150/25" 4 640 & node tmp/web/tools/drape.mjs tmp/z$1.png "0/0,-31/7,-90/0,180/0" 2 1000 & wait
node tmp/web/tools/linecam.mjs tmp/lc && $P tools/linecheck.py tmp/lc --csv
