# 走.sh 名 [看形参数...]
cd "$(dirname "$0")"; export PYTHONUTF8=1; D:/apps/freecad/bin/python.exe 塑形.py ../tmp/$1.npz && bash b.sh 看形.py G:/Firelily_game/model3d/body3/形体3/tmp/$1.npz G:/Firelily_game/model3d/body3/形体3/tmp/$1.png "${@:2}" | grep -v Time
