# 成品的网页出图：out/网页_*.png、软化_对比.png。tmp/web9 是第九轮的网页副本，tmp/web 是现在的
cd /g/Firelily_game/model3d/hair; export PYTHONUTF8=1; cp bones.json tmp/web/models/bones.json; V="0/0,-31/7,-90/0,180/0"
HAIR_BLEND="G:/Firelily_game/model3d/hair/火莉莉_头发.blend" /g/Firelily_game/model3d/hair/tools/bl1.sh -b --factory-startup --python tmp/web/tools/export.py -- high 2>&1 | grep -iE "error|line "
node tmp/web9/tools/linecam.mjs tmp/lc9 & node tmp/web/tools/linecam.mjs tmp/lc & node tmp/web/tools/shoot.mjs ref & node tmp/web/tools/near5.mjs out/网页_耳后和背面.png &
N=800 node tmp/web/tools/phys.mjs tmp/phys.json out/网页_起风和甩头.png & node tmp/web/tools/lights.mjs tmp/lights5.png 0,-45 90,45,0,-25,-50,-90 .34 1.40 & node tmp/web/tools/closeup.mjs tmp/close.png -60,-31,0,31,60 0,25 .30 1.36 & wait
cp tmp/web/out/对照_原图.png out/网页_对照原图.png
V="0/3/.215/1.43,-30/3/.215/1.43,30/3/.215/1.43,-55/0/.215/1.43,55/0/.215/1.43,-90/0/.215/1.43,90/0/.215/1.43,180/0/.215/1.43"
Z="-30/3/.09/1.335/.05,-55/0/.09/1.335/-.02,-90/0/.09/1.335/-.06,30/3/.09/1.335/-.05,55/0/.09/1.335/.02,90/0/.09/1.335/.06,-120/0/.11/1.335/.02,180/0/.13/1.335/0"
node tmp/web9/tools/look.mjs tmp/s9.png "$V" 8 480 & node tmp/web/tools/look.mjs tmp/s10.png "$V" 8 480 & node tmp/web9/tools/look.mjs tmp/q9.png "$Z" 8 480 & node tmp/web/tools/look.mjs tmp/q10.png "$Z" 8 480 & wait
/d/apps/freecad/bin/python.exe tools/soft_cmp.py
