# 一次跑完：算形变 → 存 blend → 导出网页模型（high 约 35 秒；LOW=1 连低面版一起）
cd "$(dirname "$0")"; export PYTHONUTF8=1; HERE=$(pwd -W); set -e
[ -f tmp/src.npz ] || D:/apps/blender/blender.exe -b --factory-startup --python steps/dump.py >/dev/null 2>&1
D:/apps/freecad/bin/python.exe feat2.py tmp/k.pkl
D:/apps/blender/blender.exe -b --factory-startup --python build.py -- tmp/k.pkl 火莉莉_头.blend 2>&1 | grep -E "形变|Error|assert|Trace|line"
FL_HEAD="$HERE/火莉莉_头.blend" D:/apps/blender/blender.exe -b --factory-startup --python web/tools/export.py -- high $([ -n "$LOW" ] && echo low) 2>&1 | grep -E "GLB|Error|Trace|line|接缝"
