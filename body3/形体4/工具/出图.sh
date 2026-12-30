# 出图.sh 名：交付要用的所有底图（姿势每个约一分钟）
cd "$(dirname "$0")"; export PYTHONUTF8=1; T=G:/Firelily_game/model3d/body3/形体4/tmp; N=$1; v(){ bash b.sh 看形.py $T/$N.npz "$@" | grep -v Time; }
bash 五.sh $N
v $T/${N}_灰.png hair cloth rake cols=4 h=1100 crop=.45,1.62 w=.62 180 90 -142 38
v $T/${N}_线.png wire cols=3 h=1300 crop=.40,1.34 w=.46 0 90 180
v $T/p1.png hair cloth clay pose=1 cols=5 h=900 w=.62 0 45 90 -142 180
v $T/p2.png hair cloth clay pose=2 cols=5 h=900 w=.62 0 45 90 -142 180
v $T/p3.png hair cloth clay pose=3 cols=5 h=900 w=.62 0 -45 90 -142 180
v $T/p弯.png hair cloth clay pose=弯 cols=4 h=900 w=.85 crop=-.03,1.45 cy=-.1 45 90 -120 -45
v $T/p坐.png hair cloth clay pose=坐 cols=4 h=900 w=.80 crop=-.05,1.30 cy=.13 90 38 145 0
D:/apps/freecad/bin/python.exe 对照坐.py $T/p坐.png $T/坐对照.png; echo 完
