# mac.sh 标签 [Q]  出四行：鼻嘴左、鼻嘴右、睫毛、唇侧
cd "$(dirname "$0")"; T=$1; export Q=$2; rm -f m_$T*
J(){ python - "$@" <<'P'
import sys; sg,x,y,z,h=map(float,sys.argv[1:6]); print([[sg*float(a),float(sys.argv[6]),x,y,z,h] for a in sys.argv[7].split(',')])
P
}
(N=${T}a JOBS=$(J -1 0 1.356 .148 .075 3 36,41,46,50,54,58,64) node mac.mjs; bash mrow.sh ${T}a) &
(N=${T}b JOBS=$(J 1 0 1.356 .148 .075 3 36,41,46,50,54,58,64) node mac.mjs; bash mrow.sh ${T}b) &
(N=${T}c JOBS=$(J -1 -.03 1.408 .13 .08 3 44,48,52,55,58,62,66) node mac.mjs; bash mrow.sh ${T}c) &
(N=${T}d JOBS=$(J -1 0 1.337 .143 .05 3 58,64,70,76,82,90,98) node mac.mjs; bash mrow.sh ${T}d) &
wait; ffmpeg -v error -y -i r_${T}a.png -i r_${T}b.png -i r_${T}c.png -i r_${T}d.png -filter_complex vstack=4 mac_$T.png
