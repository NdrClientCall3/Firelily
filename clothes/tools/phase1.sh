# 第一阶段对照图：上排我们四角度，下排原图
cd "$(dirname "$0")"; export PYTHONUTF8=1; P=/d/apps/freecad/bin/python.exe; T=G:/Firelily_game/model3d/clothes/tmp
/d/apps/blender/blender.exe -b --factory-startup --python stage.py -- $T/st $1 $2 $3 full near nobow feet=A_feet save=G:/Firelily_game/model3d/clothes/steps/第一阶段.blend 2>&1 | grep -E "Error|line [0-9]"
cd ../tmp; $P ../tools/sheet.py ../out/第一阶段_对照.png 900 正面=st_0.png@50,20,500,1250 半侧=st_1.png@70,20,460,1250 正侧=st_2.png@130,20,330,1250 "背面（偏 12 度）=st_3.png@50,20,500,1250" "原图 03=o3c.png@0,8,439,1180" "原图 04=z04.png@40,40,740,1000" NL 上身正面=st_n0.png "原图 02=z02.png@150,0,1000,920" 上身背面=st_n3.png "原图 03=z03.png@120,30,840,840"
$P ../tools/sheet.py ../out/第一阶段_近看.png 520 正面=st_n0.png 半侧=st_n1.png 正侧=st_n2.png 背面=st_n3.png NL 俯25=st_n4.png 仰10=st_n5.png 背俯25=st_n6.png 侧俯20=st_n7.png
