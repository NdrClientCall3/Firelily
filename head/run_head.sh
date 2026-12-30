cd /g/Firelily_game/model3d/head; export PYTHONIOENCODING=utf8; for s in ${@:-05 06 07 08 09 10 14}; do /d/apps/freecad/bin/python.exe steps/step${s}_*.py < /dev/null 2>&1 | tail -1; done
