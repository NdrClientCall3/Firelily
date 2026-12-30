# bash sheet2.sh 图名 裙名 安全裤名：灰模一排、上色一排、原图一排；近看；单件检查（裙子、安全裤都不带身体）
cd "$(dirname "$0")/../tmp"; export PYTHONUTF8=1; P=/d/apps/freecad/bin/python.exe
$P ../tools/sheet.py ../out/$1_对照.png 760 灰模正面=s2g_0.png 半侧=s2g_1.png 正侧=s2g_2.png "背面（偏 12 度）=s2g_3.png" 背俯25=s2g_4.png NL 上色正面=s2t_0.png 半侧=s2t_1.png 正侧=s2t_2.png "背面（偏 12 度）=s2t_3.png" 背俯25=s2t_4.png NL "原图 02=z02.png@180,0,960,920" "原图 04=z04.png@40,40,900,1000" "原图 03 背面=z03.png@120,30,1000,1400" "原图 03 全身=o3c.png@0,8,439,1180"
$P ../tools/sheet.py ../out/$1_近看.png 620 灰模=s2g_z0.png 半侧=s2g_z1.png 正侧=s2g_z2.png NL 上色=s2t_z0.png 半侧=s2t_z1.png 正侧=s2t_z2.png
/d/apps/blender/blender.exe -b --factory-startup --python ../tools/solo.py -- $2 $3 2>&1 | grep -E "Error|line"
$P ../tools/sheet.py ../out/$1_单件.png 480 "裙子单独=solo_0.png" "裙摆的折叠=solo_1.png" "安全裤 正面=solo_2.png" 半侧=solo_3.png 背面=solo_4.png
