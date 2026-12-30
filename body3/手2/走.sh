#!/bin/bash
cd /g/Firelily_game/model3d/body3/手2; export PYTHONUTF8=1; D:/apps/freecad/bin/python.exe 建网.py tmp/$1.npz && for g in ${2:-十 近}; do bash 看.sh 看手.py tmp/$1_$g.png $g 380 460 150 tmp/$1.npz | grep -v Time; done; true
