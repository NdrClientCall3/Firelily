# 第 5 步 侧面和鬓发：形状数据在 tools/table.py、tools/shell.py，这里生成到本步为止
cd /g/Firelily_game/model3d/hair; export PYTHONUTF8=1
NT=1 bash go.sh 5 s0,s1,s2,t3 split 1.6
cp tmp/w.blend steps/step05_侧面和鬓发.blend
/d/apps/freecad/bin/python.exe tools/step.py 5
