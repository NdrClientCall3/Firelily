# 手的八个方向，和 手.jpg 并排。用法 bash tools/hand8.sh npz 输出png
cd "$(dirname "$0")/.."; W=.20:.215:2000; N=$1
v(){ D:/apps/blender/blender.exe -b --factory-startup --python tools/bl_body.py -- $N - tmp/h_ "$@" 2>&1 | grep -iE "error|Traceback|line "; }
v 0:s:0:0:1.003:0:.062:$W 1:s:180:0:1.003:0:.062:$W 2:s:-90:0:1:0:.062:$W 3:s:90:0:1:0:.062:$W &
v 4:s:180:72:1.003:0:.07:$W 5:s:-25:0:1.003:0:.062:$W 6:s:-155:0:1.003:0:.062:$W 7:w:0:0:1.003:0:.062:$W &
wait
D:/apps/freecad/bin/python.exe tools/hand8.py $2
