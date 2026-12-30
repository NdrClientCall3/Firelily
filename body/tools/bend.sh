cd "$(dirname "$0")/.."; export PYTHONUTF8=1; P=D:/apps/freecad/bin/python.exe; $P tools/bend.py || exit 1
for k in 0 1; do D:/apps/blender/blender.exe -b --factory-startup --python tools/rposes.py -- tmp/bend.npz tmp/bend$k.json 2>&1 | grep -iE "error|Traceback|line " & done; wait
$P tools/bend_sheet.py $1 ${2:-260}
