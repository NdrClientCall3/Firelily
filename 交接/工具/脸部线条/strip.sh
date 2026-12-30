cd "$(dirname "$0")"; ffmpeg -v error -y $(for i in 0 1 2 3 4 5 6 7 8 9; do echo -i $1_$i.png; done) -filter_complex "hstack=10,crop=iw:ih*.62:0:ih*.2,scale=3200:-1" s_$1.png
