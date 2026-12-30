cd "$(dirname "$0")"; export PYTHONUTF8=1; n=$1; /d/apps/blender/blender.exe -b --factory-startup --python see_sk.py -- $n 2>&1 | grep -E "Error|line|翻|余量"
cd ../tmp; /d/apps/freecad/bin/python.exe ../tools/sheet.py v_$n.png 480 "正面 $n=v_${n}_0.png" 半侧=v_${n}_1.png 正侧=v_${n}_2.png 背面=v_${n}_3.png NL 俯25=v_${n}_4.png 裙单独_低角度=v_${n}_5.png 俯视=v_${n}_6.png 裙单独_摆边=v_${n}_7.png
