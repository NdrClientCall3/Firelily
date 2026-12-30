#!/bin/bash
cd /g/Firelily_game/model3d/body3/手2; export PYTHONUTF8=1 OMP_NUM_THREADS=6 OPENBLAS_NUM_THREADS=6; D:/apps/freecad/bin/python.exe 建网.py tmp/n8.npz | tail -2; bash 看.sh 对照.py tmp/n8.npz tmp/对.png | grep -E "Error|line"; true
