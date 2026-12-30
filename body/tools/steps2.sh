# 第 5–12 步：每步存 blend，教程同角度并排
cd "$(dirname "$0")/.."; export PYTHONUTF8=1; P=D:/apps/freecad/bin/python.exe
for i in 5 6 7 8 9 10 11; do $P build.py $i tmp/s$i.npz >/dev/null & done; wait
b(){ D:/apps/blender/blender.exe -b --factory-startup --python tools/bl_body.py -- "$@" 2>&1 | grep -iE "error|Traceback|line "; }
W=.22:.17:2000
for i in 5 6 7 8; do (b tmp/s$i.npz steps/step0$i.blend tmp/x_; b tmp/s${i}_手.npz - tmp/p${i}_ a:l:0:0:1:0:.075:$W b:l:-50:25:1:0:.075:$W c:w:0:0:1:0:.075:$W d:w:-90:0:1:0:.075:$W e:w:180:0:1:0:.075:$W) & done; wait
F=.26:.20:1700
(b tmp/s9.npz steps/step09.blend tmp/p9_ a:l:0:80:.088:-.14:.02:.13:.10:3400 b:l:30:30:.088:-.14:.02:.13:.10:3400 c:l:90:0:.088:-.14:.02:.13:.10:3400) &
(b tmp/s10.npz steps/step10.blend tmp/p10_ a:l:90:0:.088:-.05:.06:$F b:w:90:0:.088:-.05:.06:$F c:w:25:35:.088:-.06:.05:$F d:w:0:0:.088:-.06:.06:$F e:l:25:35:.088:-.06:.05:$F) &
(b tmp/s11.npz steps/step11.blend tmp/p11_ a:l:0:0:0:0:.45:.60:.80:700 b:l:180:0:0:0:1.12:.70:.52:900 c:w:0:0:0:0:.8:.80:1.62:600 d:w:90:0:0:0:.8:.80:1.62:600 e:w:180:0:0:0:.8:.80:1.62:600 f:w:31:0:0:0:.8:.80:1.62:600) &
(b tmp/s11.npz steps/step12.blend tmp/p12_ head a:w:20:8:0:-.02:1.27:.36:.26:1700 b:s:20:8:0:-.02:1.27:.36:.26:1700 c:s:90:0:0:-.02:1.27:.36:.26:1700) & wait
rm -f steps/*.blend1; $P tools/steps2_sheet.py
