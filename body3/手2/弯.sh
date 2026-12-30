#!/bin/bash
cd /g/Firelily_game/model3d/body3/手2; export PYTHONUTF8=1; D:/apps/freecad/bin/python.exe 权重.py && for g in 握拳 捏 张开 扶边; do bash 看.sh 看手.py tmp/q_$g.png ${1:-弯} 380 400 ${2:-130} tmp/pose_$g.npz | grep -v Time; done; D:/apps/freecad/bin/python.exe ../tools/拼.py tmp/弯.png 1 tmp/q_握拳.png tmp/q_捏.png tmp/q_张开.png tmp/q_扶边.png
