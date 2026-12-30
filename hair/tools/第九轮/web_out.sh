# 成品的网页出图：out/网页_*.png、竖直_三版对比.png。tmp/web6、tmp/web7 是第六、七轮的网页副本，tmp/web 是现在的
cd /g/Firelily_game/model3d/hair; export PYTHONUTF8=1; cp bones.json tmp/web/models/bones.json; V="0/0,-31/7,-90/0,180/0"
HAIR_BLEND="G:/Firelily_game/model3d/hair/火莉莉_头发.blend" /d/apps/blender/blender.exe -b --factory-startup --python tmp/web/tools/export.py -- high 2>&1 | grep -iE "error|line "
node tmp/web8/tools/linecam.mjs tmp/lc8 & node tmp/web/tools/linecam.mjs tmp/lc & node tmp/web/tools/shoot.mjs ref & node tmp/web/tools/near5.mjs out/网页_耳后和背面.png &
N=800 node tmp/web/tools/phys.mjs tmp/phys.json out/网页_起风和甩头.png & node tmp/web/tools/lights.mjs tmp/lights5.png 0,-45 90,45,0,-25,-50,-90 .34 1.40 & node tmp/web/tools/closeup.mjs tmp/close.png -60,-31,0,31,60 0,25 .30 1.36 & wait
cp tmp/web/out/对照_原图.png out/网页_对照原图.png
/d/apps/freecad/bin/python.exe - <<'P'
import sys; sys.path.insert(0,'tools')
from sheet import *
def z(d,x0,x1): i=Image.open('tmp/%s/y0.png'%d).convert('RGB'); return i.crop((x0,420,x1,2860)).resize((int((x1-x0)*.62),int(2440*.62)),Image.LANCZOS)
W=Image.new('RGB',(40,10),(255,255,255)); o=[]
for x0,x1,t in ((1190,1760,'她右侧'),(2870,3440,'她左侧')): o.append(row([lab(z('lc8',x0,x1),'改前 '+t,28),lab(z('lc',x0,x1),'改后 '+t,28)],8))
r=Image.new('RGB',(o[0].width+o[1].width+60,o[0].height),(255,255,255)); r.paste(o[0],(0,0)); r.paste(o[1],(o[0].width+60,0)); r.save('out/缝线_前后对比.png')
P
