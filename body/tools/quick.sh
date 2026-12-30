cd "$(dirname "$0")/.."; export PYTHONUTF8=1; P=D:/apps/freecad/bin/python.exe
($P build.py 8 tmp/r8.npz ref >/dev/null && bash tools/hand8.sh tmp/r8_手.npz tmp/hand8.png) & ($P build.py 11 tmp/s11.npz && $P rig.py && bash tools/near.sh tmp/near.png) & wait
