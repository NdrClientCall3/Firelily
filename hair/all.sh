# 一轮看图
cd /g/Firelily_game/model3d/hair; bash see.sh || exit 1
(bash big.sh y90_0,y270_0,y0_0,y180_0,y315_0,y225_0 tmp/big.png 3 & bash near.sh tmp/near.png e60_0,e300_0,e120_-10,e240_-10,e60_25,e330_-15 & wait)
(bash sway.sh & /d/apps/blender/blender.exe -b tmp/w.blend --python tools/check.py 2>&1 | grep -E "CHK|Error" & wait)
