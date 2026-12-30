# 四步的对照图：教程同角度（低面加线）、平滑灰模加线、参考图同角度
cd "$(dirname "$0")/.."; P=D:/apps/freecad/bin/python.exe; B="D:/apps/blender/blender.exe -b --factory-startup --python tools/bl_body.py --"
W="0.754342:1.667494:755.625"
for i in 1 2 3 4; do $P build.py $i tmp/s$i.npz; done
r(){ "$@" 2>&1 | grep -iE "error|Traceback|line "; }
r $B tmp/s1.npz steps/step01.blend tmp/p1_ head a:l:0:0:0:0:1.27:.300:.200:2000 b:w:0:0:0:0:1.27:.300:.200:2000 c:w:90:0:0:0:1.27:.300:.200:2000 d:w:180:0:0:0:1.27:.300:.200:2000 &
r $B tmp/s2.npz steps/step02.blend tmp/p2_ head a:l:90:0:0:-.03:1.14:.60:.40:1000 b:w:90:0:0:-.03:1.14:.60:.40:1000 c:w:0:0:0:0:1.14:.60:.40:1000 d:w:180:0:0:0:1.14:.60:.40:1000 &
r $B tmp/s3.npz steps/step03.blend tmp/p3_ a:l:0:0:0:0:.50:1.35:.90:560 b:l:0:0:0:0:.42:.45:.30:1680 c:w:0:0:0:0:.50:.60:.90:900 d:w:90:0:0:-.03:.50:.60:.90:900 e:w:180:0:0:0:.50:.60:.90:900 f:w:0:0:0:0:.42:.45:.30:1680 &
r $B tmp/s4.npz steps/step04.blend tmp/p4_ a:l:0:89.9:.2:0:1:.66:.44:1000 b:w:0:89.9:.2:0:1:.66:.44:1000 c:w:0:0:.2:0:1.03:.45:.45:1200 d:w:90:0:0:-.02:1.03:.45:.45:1200 e:w:180:0:.2:0:1.03:.45:.45:1200 &
wait
$P tools/steps_sheet.py
