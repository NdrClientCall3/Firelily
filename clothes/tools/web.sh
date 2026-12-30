# 用自己的网页副本看：导出 tmp/bind.blend（或 SRC），再出图
cd "$(dirname "$0")/.."; cp web/hair.js webtest/hair.js; cp web/sit.js webtest/sit.js; cd webtest; for l in ${LOD:-high low}; do FL_WEAR=${SRC:-G:/Firelily_game/model3d/clothes/tmp/bind.blend} /d/apps/blender/blender.exe -b --factory-startup --python tools/export.py -- $l 2>&1 | grep -E "Error|line [0-9]|没被衣服|GLB|缺属性" | cut -c1-120; done
