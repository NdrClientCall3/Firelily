cd "$(dirname "$0")/.."; export PYTHONUTF8=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
for n in 握拳 比食指 捏合 半握 原图捏信封 原图搭箱沿 原图扒箱沿; do D:/apps/freecad/bin/python.exe tools/posefit.py $n & done; wait
