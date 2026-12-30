# 第十轮的一轮：it.sh 的精简版，同时只开一个 Blender
cd /g/Firelily_game/model3d/hair; export PYTHONUTF8=1 PYTHONIOENCODING=utf8; B=/d/apps/blender/blender.exe; P=/d/apps/freecad/bin/python.exe
$P tools/gen.py 9 || exit 1
$B -b ../head/火莉莉_头.blend --python tools/build.py -- tmp/strands.pkl tmp/w.blend 2>&1 | grep -iE "error|line "
$B -b tmp/w.blend --python tools/check.py 2>&1 | grep -E "CHK|Error"; $B -b tmp/w.blend --python tools/bandchk.py 2>&1 | grep -E "CHK|Error"
cp bones.json tmp/web/models/bones.json; HAIR_BLEND=G:/Firelily_game/model3d/hair/tmp/w.blend $B -b --factory-startup --python tmp/web/tools/export.py -- high 2>&1 | grep -iE "error|line "
node tmp/web/tools/look.mjs tmp/k$1.png "0/3,-31/5,-55/0,-90/0,180/0,31/5,55/0,90/0" 4 640 & node tmp/web/tools/linecam.mjs tmp/lc && $P tools/linecheck.py tmp/lc; wait
