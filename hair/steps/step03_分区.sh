# 第 3 步 分区：形状数据在 tools/table.py、tools/shell.py，这里生成到本步为止
cd /g/Firelily_game/model3d/hair; export PYTHONUTF8=1
NT=1 bash go.sh 3 s0,s1,s2,s3,t0 split 1.6
cp tmp/w.blend steps/step03_分区.blend
/d/apps/freecad/bin/python.exe tools/step.py 3
