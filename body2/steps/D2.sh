cd /g/Firelily_game/model3d/body2; export PYTHONUTF8=1; P=D:/apps/freecad/bin/python.exe; B="D:/apps/blender/blender.exe -b --factory-startup --python-exit-code 1 --python G:/Firelily_game/model3d/body2/steps"
bash steps/run.sh 35 -- 正全:f 侧全:s 细正:f 细背 | grep -v '^('; $P steps/compose.py 35 "-21942:弯肘:t" "-21984:背" "-21984:放下" -- 正全:f 侧全:s 细正:f 细背
timeout 100 $B/36.py 2>&1 | grep -E 'INFO|CHK|Error|line'; timeout 100 $B/final.py 2>&1 | grep -E 'INFO|CHK|Error|line'; $P steps/measure.py 36 1 t > tmp_a/D_width.txt
