#!/bin/bash
# run.sh 步号 拼图参数...
export PYTHONUTF8=1; cd /g/Firelily_game/model3d/body2; n=$1; shift; rm -f tmp_a/${n}_*
timeout 110 D:/apps/blender/blender.exe -b --factory-startup --python-exit-code 1 --python G:/Firelily_game/model3d/body2/steps/$n.py 2>&1 | grep -E 'CHK|INFO|Error|error|File|assert' ; D:/apps/freecad/bin/python.exe steps/compose.py $n "$@"
