cd "$(dirname "$0")"; f=$(ls m_$1_*.png); n=$(echo "$f"|wc -l); ffmpeg -v error -y $(for x in $f; do echo -i $x; done) -filter_complex "hstack=$n,scale=$((n*400)):-1" r_$1.png
