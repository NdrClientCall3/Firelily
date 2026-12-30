# 交付图二：整体对照、十二角度、上色（带头和最新头发）
cd "$(dirname "$0")/.."; export PYTHONUTF8=1; P=D:/apps/freecad/bin/python.exe; W=.754342:1.667494; Z=$W:755.625; HD=.16:.24:2300
b(){ D:/apps/blender/blender.exe -b --factory-startup --python tools/bl_body.py -- tmp/s11.npz - tmp/o_ "$@" 2>&1 | grep -iE "error|Traceback|line "; }
b hair f:s:0:0:0:0:.8:$Z q:s:31:0:-.0153:-.0092:.8:$Z s:s:90:0:0:.0069:.8:$Z b:s:180:0:0:0:.8:$Z t:s:20:25:0:-.03:.8:$Z $(for i in 0 1 2 3 4 5; do echo a$i:s:$((i*30)):0:0:-.01:.8:$Z; done) &
b hair $(for i in 6 7 8 9 10 11; do echo a$i:s:$((i*30)):0:0:-.01:.8:$Z; done) &
b h0:s:90:0:.32:-.07:.77:$HD h1:s:0:0:.32:-.07:.77:$HD h2:s:-90:0:.32:-.07:.77:$HD h3:s:180:0:.32:-.07:.77:$HD h4:s:45:0:.32:-.07:.77:$HD h5:s:135:0:.32:-.07:.77:$HD h6:s:-35:0:.32:-.07:.77:$HD h7:s:60:45:.32:-.07:.77:$HD &
D:/apps/blender/blender.exe -b ../hair/火莉莉_头发.blend --python tools/toon_all.py -- tmp/t_ 1511.25 .0020 f:0:0:0:0:.8:$W q:31:0:-.0153:-.0092:.8:$W s:90:0:0:.0069:.8:$W b:180:0:0:0:.8:$W t:20:25:0:-.03:.8:$W 2>&1 | grep -E "rror|line" &
wait; $P tools/inner.py; D:/apps/blender/blender.exe -b --factory-startup --python tools/rposes.py -- tmp/in.npz tmp/in.json >/dev/null 2>&1; $P tools/out2.py
