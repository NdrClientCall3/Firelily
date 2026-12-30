# 交付图一：手、脚、弯曲、走线（先跑完 build 11、rig、final）
cd "$(dirname "$0")/.."; export PYTHONUTF8=1; P=D:/apps/freecad/bin/python.exe; mkdir -p out
$P build.py 8 tmp/r8.npz ref >/dev/null
(bash tools/hand8.sh tmp/r8_手.npz out/手_八方向.png) & (bash tools/near.sh out/手_近看.png) & (bash tools/handpose.sh out/手_姿势.png) & (bash tools/bend.sh out/弯曲测试.png 300) & wait
bash tools/orig.sh out/手_原图姿势.png
W=.754342:1.667494:755.625
bash tools/shot.sh tmp/s11.npz foot0:s:0:0:.088:-.06:.07:.26:.18:2600 foot1:s:35:20:.088:-.06:.05:.26:.18:2600 foot2:s:90:0:.088:-.06:.06:.26:.18:2600 foot3:s:-90:0:-.088:-.06:.06:.26:.18:2600 foot4:s:180:0:.088:-.06:.07:.26:.18:2600 foot5:w:25:40:.088:-.08:.04:.26:.18:2600 foot6:s:10:55:.088:-.13:.02:.16:.11:4200 foot7:s:0:-70:.088:-.05:.0:.32:.22:2100 foot8:s:150:15:.088:-.06:.05:.26:.18:2600 wa:w:0:0:0:0:.8:$W wb:w:31:0:0:0:.8:$W wc:w:90:0:0:.0069:.8:$W wd:w:180:0:0:0:.8:$W we:w:-50:0:-.30:-.06:.77:.20:.24:3000 wf:w:130:0:.30:-.06:.77:.20:.24:3000
$P tools/tile.py out/脚_各角度.png 3 640 tmp/c_foot{0,1,2,3,4,5,6,7,8}.png; $P tools/tile.py out/布线.png 4 760 tmp/c_wa.png tmp/c_wb.png tmp/c_wc.png tmp/c_wd.png
