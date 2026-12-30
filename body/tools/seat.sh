cd "$(dirname "$0")/.."; export PYTHONUTF8=1; P=D:/apps/freecad/bin/python.exe; $P tools/seat.py data || exit 1
(D:/apps/blender/blender.exe -b --factory-startup --python tools/rposes.py -- tmp/seat.npz tmp/seat.json 2>&1 | grep -iE "error|line ") &
W=.86:1.10; (TPOSE=G:/Firelily_game/model3d/body/tmp/seat_toon.npz D:/apps/blender/blender.exe -b ../hair/火莉莉_头发.blend --python tools/toon_all.py -- tmp/sttoon_ 1200 .0020 0:90:0:0:-.13:1.08:$W 1:140:12:0:-.13:1.08:$W 2:35:10:0:-.13:1.08:$W 3:0:0:0:-.13:1.08:$W 4:180:0:0:-.13:1.08:$W 2>&1 | grep -E "rror|line") & wait
$P tools/seat.py sheet
