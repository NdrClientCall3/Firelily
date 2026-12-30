# bash tn.sh 上衣 领 裙 → tmp/tn.png 上色描边预览
cd "$(dirname "$0")"; B="/d/apps/blender/blender.exe -b --factory-startup --python"; $B finish_sk.py -- $3 2>&1 | grep -E "收尾|Error|line"
$B stage2.py -- G:/Firelily_game/model3d/clothes/tmp/tn $1 $2 $3 toon zoom 2>&1 | grep -E "Error|line [0-9]|褶深"; cd ../tmp; PYTHONUTF8=1 /d/apps/freecad/bin/python.exe ../tools/sheet.py tn.png 700 正面=tn_0.png 半侧=tn_1.png 正侧=tn_2.png 背面=tn_3.png 背俯=tn_4.png NL f=tn_z0.png g=tn_z1.png h=tn_z2.png
