# 成品的网页出图：out/网页_*.png、下垂_前后对比.png。tmp/web6 是第六轮的网页副本，tmp/web 是现在的
cd /g/Firelily_game/model3d/hair; export PYTHONUTF8=1; cp bones.json tmp/web/models/bones.json; V="0/0,-31/7,-60/0,-90/0,-120/0,180/0"
HAIR_BLEND="G:/Firelily_game/model3d/hair/火莉莉_头发.blend" /d/apps/blender/blender.exe -b --factory-startup --python tmp/web/tools/export.py -- high 2>&1 | grep -iE "error|line "
node tmp/web6/tools/drape.mjs tmp/A.png "$V" 6 700 & node tmp/web/tools/drape.mjs tmp/B.png "$V" 6 700 & node tmp/web/tools/shoot.mjs ref & node tmp/web/tools/near5.mjs out/网页_耳后和背面.png &
N=800 node tmp/web/tools/phys.mjs tmp/phys.json out/网页_起风和甩头.png & node tmp/web/tools/lights.mjs tmp/lights5.png 0,-45 90,45,0,-25,-50,-90 .34 1.40 & node tmp/web/tools/closeup.mjs tmp/close.png -60,-31,0,31,60 0,25 .30 1.36 & wait
cp tmp/web/out/对照_原图.png out/网页_对照原图.png
/d/apps/freecad/bin/python.exe - <<'P'
import sys; sys.path.insert(0,'tools')
from sheet import *
A,B=[Image.open('tmp/%s.png'%k).convert('RGB') for k in 'AB']
def cap(i,t): o=Image.new('RGB',(i.width,i.height+44),(244,243,241)); o.paste(i,(0,44)); return lab(o,t,28)
col([cap(A,'改前（第六轮）'),cap(B,'改后')],6).save('out/下垂_前后对比.png')
P
