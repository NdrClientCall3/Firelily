# go.sh 步数 视角 模式 倍数：生成、建、渲染（toon 用 ko 倍数）
cd /g/Firelily_game/model3d/hair; export PYTHONIOENCODING=utf8 PYTHONUTF8=1; B=/g/Firelily_game/model3d/hair/tools/bl1.sh
/d/apps/freecad/bin/python.exe tools/gen.py $1 || exit 1
$B -b ../head/火莉莉_头.blend --python tools/build.py -- tmp/strands.pkl tmp/w.blend 2>&1 | grep -iE "error|line "
for m in $3; do $B -b tmp/w.blend --python tools/wb.py -- $m tmp/$m $2 ${4:-2} 2>&1 | grep -iE "error|line " & done
if [ -z "$NT" ]; then
$B -b tmp/w.blend --python tools/toon.py -- tmp/toon r05 1.4 1.7 FFFFFF 2>&1 | grep -iE "error|line " &
$B -b tmp/w.blend --python tools/toon.py -- tmp/toon r02 3.2 .95 F2F2F2 2>&1 | grep -iE "error|line " &
$B -b tmp/w.blend --python tools/toon.py -- tmp/toon r01 4.8 .65 F2F2F2 2>&1 | grep -iE "error|line " &
$B -b tmp/w.blend --python tools/toon.py -- tmp/toon r04,r03 7 .36 F2F2F2 2>&1 | grep -iE "error|line " &
fi; wait
