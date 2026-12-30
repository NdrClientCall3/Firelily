#!/bin/bash
# 同一时间只开一个 Blender：排队用
L=G:/Firelily_game/model3d/hair/tmp/bl.lock; until mkdir "$L" 2>/dev/null; do sleep .4; done
trap 'rmdir "$L"' EXIT; /d/apps/blender/blender.exe "$@"
