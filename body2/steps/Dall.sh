cd /g/Firelily_game/model3d/body2; export PYTHONUTF8=1
B="D:/apps/blender/blender.exe -b --factory-startup --python-exit-code 1 --python G:/Firelily_game/model3d/body2/steps"
bash steps/D1.sh | grep -E 'INFO|Error|assert|非四边 \[\['; timeout 100 $B/headcopy.py 2>&1 | grep -E 'Error|line'; bash steps/D2.sh | grep -E 'INFO|CHK 身|Error|assert'; grep -E '超|1.10|1.08' tmp_a/D_width.txt; bash steps/D3.sh
