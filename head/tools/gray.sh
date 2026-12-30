# gray.sh npz 前缀 视角 倍数 输出：平滑灰模并排（参考/模型/轮廓叠加）
export PYTHONPATH="G:/Firelily_game/model3d/head/tools;G:/Firelily_game/model3d/head"
/d/apps/blender/blender.exe -b --factory-startup --python tools/rend.py -- $1 $2 $3 $4 $6 $7 > tmp/log_gray.txt 2>&1
/d/apps/blender/4.5/python/bin/python.exe tools/shade.py $2 $5 $3
