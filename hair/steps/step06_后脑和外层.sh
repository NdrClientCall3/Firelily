# 第 6 步 后脑和外层：形状数据在 tools/table.py、tools/shell.py，这里生成到本步为止
cd /g/Firelily_game/model3d/hair; export PYTHONUTF8=1
NT=1 bash go.sh 6 s2,s3,t2,t0 split 1.6
cp tmp/w.blend steps/step06_后脑和外层.blend
/d/apps/freecad/bin/python.exe tools/step.py 6
