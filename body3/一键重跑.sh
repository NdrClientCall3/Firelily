#!/bin/bash
# 换手、换脚只改下面两行
export SHOU="G:/Firelily_game/model3d/body3/输入/手和脚.blend"
export JIAO="G:/Firelily_game/model3d/body3/脚/脚.blend"
set -e; cd /g/Firelily_game/model3d/body3
run(){ D:/apps/blender/blender.exe -b --factory-startup --python-exit-code 1 --python "$1" -- "${@:2}" > tmp/log.txt 2>&1 || { tail -15 tmp/log.txt; echo "停在 $1"; exit 1; }; grep -vE '^(Fra|Saved|Time:| Time|$|Blender |Read blend)' tmp/log.txt || true; }
run 做04_接手放臂.py; run 做05_合头.py; run 做06_接脚收尾.py; run 做07_合并成品.py; run 侧面调直.py; run tools/量.py
if [ "$1" = "图" ]; then
  B=G:/Firelily_game/model3d/body3; run 出图_侧面.py $B/steps/07_调直前.blend 前 8; run 出图_侧面.py $B/火莉莉_身体_未绑定.blend 后 -7; PYTHONUTF8=1 D:/apps/freecad/bin/python.exe tools/拼6.py; echo 出图好了
fi
