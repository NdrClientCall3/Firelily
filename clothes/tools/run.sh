# bash run.sh 脚本 名字 键=值... （后台跑，日志在 tmp/名字.log）
cd "$(dirname "$0")"; s=$1; n=$2; shift 2; (timeout 590 /d/apps/blender/blender.exe -b -t 4 --factory-startup --python $s.py -- $n "$@" > ../tmp/$n.log 2>&1 &) 
