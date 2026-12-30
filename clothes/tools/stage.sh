# bash stage.sh 上衣 领 裙  → tmp/st_近.png tmp/st_全.png
cd "$(dirname "$0")"; export PYTHONUTF8=1; o=../tmp/st; P=/d/apps/freecad/bin/python.exe
/d/apps/blender/blender.exe -b --factory-startup --python stage.py -- G:/Firelily_game/model3d/clothes/tmp/st $1 $2 $3 ${4:-near} $5 $6 2>&1 | grep -E "Error|line"
[ "${4:-near}" = near ] && $P sheet.py ../tmp/st_near.png 480 "正面 $1 $2=${o}_n0.png" 半侧=${o}_n1.png 正侧=${o}_n2.png 背面=${o}_n3.png NL 俯25=${o}_n4.png 仰10=${o}_n5.png 背俯=${o}_n6.png 半侧俯=${o}_n7.png || $P sheet.py ../tmp/st_full.png 900 正面=${o}_0.png 半侧=${o}_1.png 正侧=${o}_2.png 背面=${o}_3.png "原图03=D:/文件/claude_temp/claude/s/993702849128/scratchpad/cmp/o3c.png@0,8,439,1180"
