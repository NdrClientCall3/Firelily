# 第 2 步 发帽：形状数据在 tools/table.py、tools/shell.py，这里生成到本步为止
cd /g/Firelily_game/model3d/hair; export PYTHONUTF8=1
/d/apps/freecad/bin/python.exe steps/step02_发帽.py steps/step02_发帽_轮廓.png
NT=1 bash go.sh 2 h0,h1,h2,h3 gray 1.6
cp tmp/w.blend steps/step02_发帽.blend
/d/apps/freecad/bin/python.exe tools/step.py 2
