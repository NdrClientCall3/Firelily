#!/bin/bash
# 从头重做：约一分半。身体文件只读
cd /g/Firelily_game/model3d/body3/手2; export PYTHONUTF8=1 OMP_NUM_THREADS=6 OPENBLAS_NUM_THREADS=6; PY=D:/apps/freecad/bin/python.exe; mkdir -p tmp out
bash 看.sh 身体数据.py && $PY 建网.py tmp/n7.npz && $PY 权重.py && $PY 属性.py && bash 看.sh 存成品.py && $PY 做骨架网格.py && bash 看.sh 图_骨架.py tmp/n7.npz x && bash 看.sh 图_交付.py && bash 看.sh 图_上色.py && $PY 拼图.py
