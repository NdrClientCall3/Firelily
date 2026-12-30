cd /g/Firelily_game/model3d/body3; bash tools/run.sh 做04_接手放臂.py;bash tools/run.sh 做05_合头.py; for q in "$@"; do bash tools/run.sh 看.py steps/05.json tmp/v$q $q 1 |grep -A9 Trace; done
