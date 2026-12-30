# 五.sh 名 [参数]：五角度 + 对照 + 躯干近景对照
cd "$(dirname "$0")"; export PYTHONUTF8=1; T=G:/Firelily_game/model3d/body3/形体4/tmp; bash b.sh 看形.py $T/$1.npz $T/$1_5.png hair cloth clay cols=5 h=1300 crop=-.0376,1.6245 w=.70 "${@:2}" 0 38 90 -142 180 | grep -v Time
D:/apps/freecad/bin/python.exe 对照.py $T/$1_5.png $T/$1_对照.png; D:/apps/freecad/bin/python.exe 对照.py $T/$1_5.png $T/$1_对照近.png .55,1.34
