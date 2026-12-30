cd /g/Firelily_game/model3d/hair; P=/d/apps/freecad/bin/python.exe; export PYTHONUTF8=1
bash go.sh 9 h0,h1,h2,h3 "gray split" 2 || exit 1; $P tools/cmp.py tmp/o.png toon:r05,r02,r01 760; $P tools/cmp.py tmp/o2.png toon:r04,r03 760; $P tools/cmp.py tmp/gray.png gray:h0,h1,h2,h3 640
