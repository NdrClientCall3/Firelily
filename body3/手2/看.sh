#!/bin/bash
cd /g/Firelily_game/model3d/body3/手2; D:/apps/blender/blender.exe -b --factory-startup --python "$1" -- "${@:2}" 2>&1 | grep -vE '^(Fra|Saved| Time|$|Blender )' | tail -30
