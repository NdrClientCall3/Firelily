cd /g/Firelily_game/model3d/body2; export PYTHONUTF8=1; P=D:/apps/freecad/bin/python.exe; B="D:/apps/blender/blender.exe -b --factory-startup --python-exit-code 1 --python G:/Firelily_game/model3d/body2/steps"; V=G:/Firelily_game/model3d/body2/tmp_a
timeout 90 $B/36F.py 2>&1 | grep -E 'INFO|CHK|Error|line'; timeout 60 $B/F_apply.py 2>&1 | grep -E 'INFO|Error|line'
[ -f tmp_a/F_前_正.png ] || timeout 110 $B/F_render.py -- $V/v0/火莉莉_身体_未绑定.blend $V/v0/火莉莉_头_收脖.blend 前 2>&1 | grep -E 'Error|line'
timeout 110 $B/F_render.py -- $V/v1/火莉莉_身体_未绑定.blend $V/v1/火莉莉_头_收脖.blend 后 2>&1 | grep -E 'Error|line'
$P steps/F_look.py
