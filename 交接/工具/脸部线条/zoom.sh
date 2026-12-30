cd "$(dirname "$0")"; ffmpeg -v error -y $(for i in 0 1 2 3 4 5 6 7; do echo -i $1_$i.png; done) -filter_complex "hstack=8,scale=3200:-1" z_$1.png
