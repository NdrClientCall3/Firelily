# 绑定到 tmp/bind.blend，成功才导出、出近看
cd "$(dirname "$0")/.."; export BD=b5; rm -f tmp/bind.blend tmp/ck_.png; /d/apps/blender/blender.exe -b --factory-startup --python tools/bind2.py -- Q G:/Firelily_game/model3d/clothes/tmp/bind.blend 2>&1 | grep -E "Error|line [0-9]|存"; [ -f tmp/bind.blend ] && bash tools/ck.sh | grep Error; echo 完
