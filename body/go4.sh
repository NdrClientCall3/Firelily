# 用法 bash go4.sh 步数 样式 [hair] ： 四视图渲染 + 对照
cd "$(dirname "$0")"; S=$1; T=${2:-g}; X=$3; P=D:/apps/freecad/bin/python.exe
$P build.py $S tmp/s$S.npz || exit 1
W="0.754342:1.667494:755.625"     # 380x840 参考像素
Z=0.8000
D:/apps/blender/blender.exe -b --factory-startup --python tools/bl_body.py -- tmp/s$S.npz tmp/v$S.blend tmp/v${T}_ $X f:$T:0:0:0:0:$Z:$W q:$T:31:0:-0.0153:-0.0092:$Z:$W s:$T:90:0:0:0.0069:$Z:$W b:$T:180:0:0:0:$Z:$W 2>&1 | grep -iE "error|Traceback|line " 
$P tools/cmp4.py tmp/v${T}_ tmp/cmp_$S$T.png
