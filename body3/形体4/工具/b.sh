#!/bin/bash
# b.sh 脚本 参数...   （一次只跑一个 Blender）
cd "$(dirname "$0")"; D:/apps/blender/blender.exe -b --factory-startup --python "$1" -- "${@:2}" 2>&1 | grep -vE '^(Fra|Saved| Time|$|Blender |Read blend)' | tail -90
