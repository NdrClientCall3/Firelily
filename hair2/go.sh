#!/bin/bash
# 重建 → 导出 → 出图。go.sh [shoot 任务…]
cd /g/Firelily_game/model3d/hair2
set -o pipefail
B=/d/apps/blender/blender.exe
$B -b --factory-startup --python-exit-code 3 --python steps/build.py 2>&1 | grep -v -E "^Blender|^Read|^$|Saved" || exit 1
$B -b --factory-startup --python-exit-code 3 --python web/tools/export.py -- high 2>&1 | grep -E "Error|Trace|File|line|GLB"
[ $# -gt 0 ] && node web/tools/shoot.mjs "$@"
exit 0
