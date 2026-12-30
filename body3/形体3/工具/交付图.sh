#!/bin/bash
# 从 火莉莉 点.npz 重出 out/ 下五张图
cd "$(dirname "$0")"; export PYTHONUTF8=1; T=G:/Firelily_game/model3d/body3/形体3/tmp; N=${1:-f}; v(){ bash b.sh 看形.py "$@" | grep -v Time; }
v $T/$N.npz $T/o1.png hair cloth cols=4 h=1100 w=.80 0 45 90 135 180 -135 -90 -45
D:/apps/freecad/bin/python.exe 起点点.py; for k in 起点f $N; do v $T/$k.npz $T/o2_$k.png hair cloth cols=4 h=900 w=.80 0 90 180 45; done
v $T/$N.npz $T/o4a.png wire cols=3 h=1100 w=.80 0 90 180; v $T/$N.npz $T/o4b.png cols=3 h=1100 w=.80 0 90 180; v $T/$N.npz $T/o4c.png bones only cols=3 h=1100 w=.80 0 90 180
v $T/$N.npz $T/o5a.png crop=.60,1.10 cx=.22 w=.36 cols=4 h=800 0 180; v $T/$N.npz $T/o5b.png crop=.60,1.10 cy=-.02 w=.36 cols=4 h=800 90; v $T/$N.npz $T/o5c.png crop=-.01,.63 w=.36 cols=4 h=900 0 45 90 180
D:/apps/freecad/bin/python.exe 拼交付.py $N
