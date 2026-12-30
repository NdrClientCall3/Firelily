# bash look.sh 名字 [键]
cd "$(dirname "$0")"; export PYTHONUTF8=1; B=/d/apps/blender/blender.exe; n=$1
[ "${2:-P}" = P ] && $B -b --factory-startup --python finish.py -- $n $FIN 2>&1 | grep -E "Error|line|收尾"
$B -b --factory-startup --python see.py -- $n ${2:-P} 2>&1 | grep -E "Error|line"
cd ../tmp; /d/apps/freecad/bin/python.exe ../tools/sheet.py v_$n.png 560 "正面 $n=v_${n}_0.png" 半侧=v_${n}_1.png 正侧=v_${n}_2.png NL 背面=v_${n}_3.png 俯25=v_${n}_4.png 仰10=v_${n}_5.png
