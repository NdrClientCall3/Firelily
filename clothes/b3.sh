# 新身体 body3 出两套：bash b3.sh [步骤...]（不给就全跑，同一时间一个 Blender）
cd "$(dirname "$0")/tools"; export PYTHONUTF8=1 BD=${BD:-b3}; n=${PRE:-N}; B="/d/apps/blender/blender.exe -b --factory-startup --python"; f="Error|line [0-9]|余量|摆位|修长|收尾|短裤|上臂|宽|离身体|安全裤|脚搬|关节|鞋长|脚 长|踝口|鞋袜|对象|补推|存 |低面袜"; r(){ echo "== $*"; $B "$@" 2>&1 | grep -E "$f"; }; S=${*:-body shirt skirt shorts tee feet pic}
for s in $S; do case $s in
body) r extract3.py; r collider.py;;
shirt) r sim_shirt.py -- ${n}_shirt; r finish.py -- ${n}_shirt; r sim_collar.py -- ${n}_collar ${n}_shirt ben=60;;
skirt) r sim_skirt.py -- ${n}_skirt0; r sim_skirt.py -- ${n}_skirt corr=${n}_skirt0; r finish_sk.py -- ${n}_skirt; r safety.py -- ${n}_safety;;
sit) (cd ../webtest; node tools/dump.mjs G:/Firelily_game/model3d/clothes/tmp/webpose.json); r sim_sit.py;;
bind) r bind2.py -- ${n} G:/Firelily_game/model3d/clothes/火莉莉_衣服_已绑定.blend; /d/apps/freecad/bin/python.exe make_hairjs.py; (cd ../sim; node sim.mjs);;
pose) SRC=G:/Firelily_game/model3d/clothes/火莉莉_衣服_已绑定.blend bash pt.sh sailor; SRC=G:/Firelily_game/model3d/clothes/火莉莉_衣服_已绑定.blend bash pt.sh tee; cp ../tmp/pt_sailor.png ../out/动作检查_水手服.png; cp ../tmp/pt_tee.png ../out/动作检查_短袖短裤.png;;
size) r size.py -- ${n}_shirt ${n}_skirt;;
feet) r shoes2npz.py;;
tee) CL_STYLE=tee r sim_shirt.py -- ${n}_tee; CL_STYLE=tee r finish.py -- ${n}_tee;;
shorts) r sim_shorts.py -- ${n}_shorts;;
pic) T=G:/Firelily_game/model3d/clothes/tmp/s3; r stage3.py -- ${T}a $n sailor toon near body feet ${OUTN:+big=G:/Firelily_game/model3d/clothes/out/${OUTN}_水手服_} save=G:/Firelily_game/model3d/clothes/steps/新身体_水手服.blend; r stage3.py -- ${T}g $n sailor near; CL_STYLE=tee r stage3.py -- ${T}b $n tee toon near body ${OUTN:+big=G:/Firelily_game/model3d/clothes/out/${OUTN}_短袖短裤_} save=G:/Firelily_game/model3d/clothes/steps/新身体_短袖短裤.blend; CL_STYLE=tee r stage3.py -- ${T}h $n tee near; r solo2.py -- so ${n}_shorts_m ${n}_shorts_band
 cd ../tmp; P=/d/apps/freecad/bin/python.exe; O=../out/${OUTN:-新身体}; $P ../tools/sheet.py ${O}_对照.png 1000 水手服=s3a_b0.png 半侧=s3a_b1.png 正侧=s3a_b2.png "背面（偏 12 度）=s3a_b3.png" "原图 03=o3c.png@0,8,439,1180" "原图 02=z02.png@180,0,960,920" NL 短袖短裤=s3b_b0.png 半侧=s3b_b1.png 正侧=s3b_b2.png "背面（偏 12 度）=s3b_b3.png" "原图 03 上身=z03.png@120,30,1000,1400"
 $P ../tools/sheet.py ${O}_近看.png 620 水手服=s3a_n0.png 半侧=s3a_n1.png 正侧=s3a_n2.png 背面=s3a_n3.png 背俯25=s3a_n4.png NL 灰模=s3g_n0.png 半侧=s3g_n1.png 正侧=s3g_n2.png 背面=s3g_n3.png 背俯25=s3g_n4.png NL 短袖短裤=s3b_n0.png 半侧=s3b_n1.png 正侧=s3b_n2.png 背面=s3b_n3.png NL 灰模=s3h_n0.png 半侧=s3h_n1.png 正侧=s3h_n2.png 背面=s3h_n3.png NL "白短裤单件"=so_0.png 半侧=so_1.png 正侧=so_2.png 背面=so_3.png
 $P ../tools/sheet.py ../out/鞋袜.png 620 正面=s3a_f0.png 前半侧=s3a_f1.png 外侧=s3a_f2.png 内侧=s3a_f3.png NL 背面=s3a_f4.png 后半侧=s3a_f5.png 后右=s3a_f6.png "原图 03=ref03.png@425,745,125,85"; cd ../tools;;
esac; done; echo 完成
