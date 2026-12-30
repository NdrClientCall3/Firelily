cd /g/Firelily_game/model3d/body2; export PYTHONUTF8=1; P=D:/apps/freecad/bin/python.exe; B="D:/apps/blender/blender.exe -b --factory-startup --python-exit-code 1 --python G:/Firelily_game/model3d/body2/steps"
rm -f tmp_a/36_* tmp_a/D_*png tmp_a/D_views.json tmp_a/Dt_*
(timeout 200 $B/36s.py 2>&1 | grep -E 'Error|line'; timeout 200 $B/Dgray.py 2>&1 | grep -E 'Error|line') &
timeout 280 $B/Dtoon.py 2>&1 | grep -E 'Error|line'; wait
$P steps/compose.py 36 "-22068:正颈" "-21984:背颈" 1504:半颈 1556:正颈 -- "细 正颈" "细 侧颈" "细 背颈" "细 半颈"
