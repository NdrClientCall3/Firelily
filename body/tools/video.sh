# 转圈：平视一圈 + 俯 25 度一圈，每圈 60 帧；已有的帧跳过，要重渲先删 tmp/tf
cd "$(dirname "$0")/.."; W=.80:1.70; mkdir -p tmp/tf
for j in 0 1 2; do v=(); for i in $(seq $j 3 119); do n=$(printf %03d $i); [ -s tmp/tf/$n.png ] && continue; if [ $i -lt 60 ]; then v+=("$n:$((i*6)):0:0:-.02:.8:$W"); else v+=("$n:$(((i-60)*6)):25:0:-.03:.8:$W"); fi; done
[ ${#v[@]} -gt 0 ] && D:/apps/blender/blender.exe -b ../hair/火莉莉_头发.blend --python tools/toon_all.py -- tmp/tf/ 640 .0020 "${v[@]}" > tmp/tf/log$j.txt 2>&1 & done; wait
ffmpeg -y -loglevel error -framerate 24 -i tmp/tf/%03d.png -c:v libx264 -crf 17 -pix_fmt yuv420p out/转圈.mp4 && ffprobe -v error -show_entries stream=nb_frames,width,height -of csv out/转圈.mp4
