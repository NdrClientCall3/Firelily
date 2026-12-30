cd /g/Firelily_game/model3d/hair; B=/g/Firelily_game/model3d/hair/tools/bl1.sh; mkdir -p tmp/tf
for j in 0 1 2 3; do ( v=""; for i in $(seq $j 4 239); do if [ $i -lt 120 ]; then v="$v,y$((i*3))_0"; else v="$v,y$(((i-120)*3))_25"; fi; done
$B -b 火莉莉_头发.blend --python tools/toon.py -- tmp/tf/f ${v:1} 1.72 1.1 E6E6E6 > tmp/tf/log$j.txt 2>&1 ) & done; wait
/d/apps/freecad/bin/python.exe - <<'P'
import shutil
for i in range(240): shutil.copy('tmp/tf/f_y%d_%d.png'%((i%120)*3,0 if i<120 else 25),'tmp/tf/%03d.png'%i)
P
ffmpeg -y -loglevel error -framerate 30 -i tmp/tf/%03d.png -vf "pad=ceil(iw/2)*2:ceil(ih/2)*2" -c:v libx264 -crf 17 -pix_fmt yuv420p out/转圈.mp4 && echo ok
