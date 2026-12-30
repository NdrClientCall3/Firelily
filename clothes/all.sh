# 换身体一键重跑（同一时间只开一个 Blender，约 5 分钟，放后台跑）：
# 正式身体要给：EX=extract2.py（没有 part 分区的身体）或 extract.py（旧素体），HEAD=配套的头.blend
# BODY=身体.blend BODYOBJ=对象名 BD=数据目录 PRE=结果名前缀 TAG=图名 bash all.sh
cd "$(dirname "$0")/tools"; export PYTHONUTF8=1 BD=${BD:-b2}; n=${PRE:-F}; TAG=${TAG:-第二阶段}; B="/d/apps/blender/blender.exe -b --factory-startup --python"; mkdir -p ../$BD; f="Error|line [0-9]|余量|边长|修长|收尾|短裤|上臂|宽|离身体|安全裤|对象|脚 长"
r(){ echo "== $*"; $B "$@" 2>&1 | grep -E "$f"; }
r ${EX:-extract2.py}; r collider.py; r ctx.py
r sim_shirt.py -- ${n}_shirt; r finish.py -- ${n}_shirt; r sim_collar.py -- ${n}_collar ${n}_shirt ben=60
r sim_skirt.py -- ${n}_skirt0; r sim_skirt.py -- ${n}_skirt corr=${n}_skirt0; r finish_sk.py -- ${n}_skirt; r safety.py -- ${n}_safety; r feet2.py -- ${n}_feet; r size.py -- ${n}_shirt ${n}_skirt
T=G:/Firelily_game/model3d/clothes/tmp/s2; r stage2.py -- ${T}g ${n}_shirt ${n}_collar ${n}_skirt zoom save=G:/Firelily_game/model3d/clothes/steps/${TAG}.blend; r stage2.py -- ${T}t ${n}_shirt ${n}_collar ${n}_skirt toon zoom
bash sheet2.sh $TAG ${n}_skirt ${n}_safety
[ -n "$BOUND" ] && r bind.py -- $n G:/Firelily_game/model3d/clothes/steps/绑定_${n}.blend     # 骨架定了才跑：BOUND=已绑定身体 BOBJ=对象 AOBJ=骨架
[ -n "$NOTEE" ] && { echo 完成; exit; }
export CL_STYLE=tee; r sim_shirt.py -- ${n}_tee; r finish.py -- ${n}_tee; unset CL_STYLE; r sim_shorts.py -- ${n}_shorts; r see_g.py -- s3g ${n}_tee_m ${n}_tee_rib ${n}_shorts_m ${n}_shorts_band
cd ../tmp; /d/apps/freecad/bin/python.exe ../tools/sheet.py ../out/${TAG}_短袖短裤.png 700 正面=s3g_0.png 半侧=s3g_1.png 正侧=s3g_2.png 背面=s3g_3.png 俯25=s3g_4.png
echo 完成
