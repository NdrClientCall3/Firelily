# 模拟并看：bash v.sh 名字 键=值...
cd "$(dirname "$0")"; export PYTHONUTF8=1; B=/d/apps/blender/blender.exe; n=$1; shift
$B -b --factory-startup --python sim_shirt.py -- $n "$@" 2>&1 | grep -E "帧|Error|line"
$B -b --factory-startup --python see.py -- $n P 2>&1 | grep -E "Error|line"
cd ../tmp; /d/apps/freecad/bin/python.exe ../tools/sheet.py v_$n.png 560 f=v_${n}_0.png q=v_${n}_1.png s=v_${n}_2.png NL b=v_${n}_3.png top=v_${n}_4.png low=v_${n}_5.png
