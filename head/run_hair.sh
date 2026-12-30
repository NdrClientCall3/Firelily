cd /g/Firelily_game/model3d/head; /d/apps/freecad/bin/python.exe tmp/sk.py; B=/d/apps/blender/blender.exe
$B -b tmp/f.blend --python hair.py -- tmp/skin.npz tmp/hair.blend 2>&1 | grep -iE "error|line "; $B -b tmp/hair.blend --python tools/color.py -- tmp/c r05h,r02h,r01h 1 FFFFFF 2>&1 | grep -iE "error|line "; /d/apps/freecad/bin/python.exe tmp/eyecmp.py h tmp/hc.png 700
