# 导出副本并放大看几个难点
cd "$(dirname "$0")/.."; bash tools/web.sh | grep -E "Error|line [0-9]|GLB [bs]" | cut -c1-90; cd webtest; Z="c,back,2,180,0,.34,1.08 d,back,2,150,0,.2,1.085 e,wave,1.6,-50,0,.4,1.1 g,idle,.5,0,0,.2,.63 h,idle,.5,-35,0,.2,.63 i,idle,.5,180,0,.2,.63 j,idle,.5,0,0,.4,.7"
for m in "" 1; do LOW=$m PW=560 PH=560 COL=7 timeout 100 node tools/mine.mjs ../tmp/ck$m.png tee $Z; done; cd ../tmp; /d/apps/freecad/bin/python.exe ../tools/sheet.py ck_.png 400 正式=ck.png NL 低面=ck1.png
