# 第 7 步 碎发：形状数据在 tools/table.py、tools/shell.py，这里生成到本步为止
cd /g/Firelily_game/model3d/hair; export PYTHONUTF8=1
NT=1 bash go.sh 7 h0,h1,h2,h3 gray 1.6
cp tmp/w.blend steps/step07_碎发.blend
/d/apps/freecad/bin/python.exe tools/step.py 7
