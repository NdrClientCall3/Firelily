# 网页渲染看图：web.sh [源blend] -> tmp/web/out/对照_原图.png、tmp/web5.png、tmp/lights5.png（只写 hair/tmp 里的副本）
D=/g/Firelily_game/model3d/hair; cd $D; cp bones.json tmp/web/models/bones.json; export HAIR_BLEND="G:/Firelily_game/model3d/hair/${1:-tmp/w.blend}"
/d/apps/blender/blender.exe -b --factory-startup --python tmp/web/tools/export.py -- high 2>&1 | grep -iE "error|line |GLB|偏差"
node tmp/web/tools/shoot.mjs ref &
node tmp/web/tools/near5.mjs tmp/web5.png &
node tmp/web/tools/lights.mjs tmp/lights5.png 0,-45 90,45,0,-25,-50,-90 .34 1.40 & wait
