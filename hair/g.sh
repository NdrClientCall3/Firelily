# 只看灰模/分色，不上色
cd /g/Firelily_game/model3d/hair; export PYTHONUTF8=1; NT=1 bash go.sh 9 h0,h1,h2,h3 "gray split" 2 || exit 1; /d/apps/freecad/bin/python.exe tools/cmp.py tmp/gray.png gray:h0,h1,h2,h3 760; /d/apps/freecad/bin/python.exe tools/cmp.py tmp/spl.png split:h0,h1,h2,h3 760
