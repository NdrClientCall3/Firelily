#!/bin/bash
# 试做：写到 stage/，用 web2（web/dev 的副本）出图，不碰正式文件
cd /g/Firelily_game/model3d/hair2; export HAIR_OUT=G:/Firelily_game/model3d/hair2/stage; set -o pipefail
B=/d/apps/blender/blender.exe
[ "$1" != x ] && { $B -b --factory-startup --python-exit-code 3 --python steps/build.py 2>&1 | grep -v -E "^Blender|^Read|^$|Saved" || exit 1; }
$B -b --factory-startup --python-exit-code 3 --python web2/tools/export.py -- ${L:-high} 2>&1 | grep -E "Error|Trace|File|GLB fire"
