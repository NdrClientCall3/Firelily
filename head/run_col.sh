# run_col.sh 视角 倍数 [no]：重算五官、组装、上色渲染、和参考拼图
cd /g/Firelily_game/model3d/head; export PYTHONIOENCODING=utf8; P=/d/apps/freecad/bin/python.exe; B=/d/apps/blender/blender.exe
if [ -z "$3" ]; then $P iris_tex.py; $P feat.py tmp/f.pkl >/dev/null || exit; $B -b --factory-startup --python assemble.py -- tmp/f.pkl tmp/f.blend steps/low15.npz 2>&1 | grep -iE "error|line " ; fi
$B -b tmp/f.blend --python tools/color.py -- tmp/c $1 $2 2>&1 | grep -iE "error|line "
