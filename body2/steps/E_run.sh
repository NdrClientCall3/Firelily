cd /g/Firelily_game/model3d/body2; export PYTHONUTF8=1
B="D:/apps/blender/blender.exe -b --factory-startup --python-exit-code 1 --python G:/Firelily_game/model3d/body2/steps"
cp tmp_a/v0/改动.json 火莉莉_头_收脖_改动.json
timeout 100 $B/37.py 2>&1 | grep -E 'INFO|Error|line|assert'
timeout 200 $B/E_render.py -- G:/Firelily_game/model3d/body2/火莉莉_身体_未绑定.blend G:/Firelily_game/model3d/body2/火莉莉_头_收脖.blend 后 2>&1 | grep -E 'Error|line'
D:/apps/freecad/bin/python.exe steps/E_sheet.py
