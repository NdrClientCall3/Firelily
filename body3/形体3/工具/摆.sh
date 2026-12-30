cd "$(dirname "$0")"; export PYTHONUTF8=1; T=G:/Firelily_game/model3d/body3/形体3/tmp; D:/apps/freecad/bin/python.exe 塑形.py ../tmp/$1.npz
for k in 1 2 3; do bash b.sh 看形.py $T/$1.npz $T/p$k.png hair cloth pose=$k cols=6 h=${2:-700} w=.62 0 45 90 180 -135 -45 | grep -v Time; done; D:/apps/freecad/bin/python.exe ../../tools/拼.py ../tmp/p.png 1 ../tmp/p1.png ../tmp/p2.png ../tmp/p3.png
