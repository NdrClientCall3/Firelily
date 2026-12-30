# 从表重新生成成品，再出 out/ 里的图（视频另见 video.sh）
cd /g/Firelily_game/model3d/hair; B=/g/Firelily_game/model3d/hair/tools/bl1.sh; P=/d/apps/freecad/bin/python.exe; export PYTHONUTF8=1
bash go.sh 9 h0,h1,h2,h3,s0,s1,s2,s3,t0,t1,t2,t3 "gray split" 2; cp tmp/w.blend 火莉莉_头发.blend
$B -b tmp/w.blend --python tools/wb.py -- wire tmp/wire h0,h1,h2,h3 2.4 2>&1 | grep -iE "error|line " 
bash round.sh 1.0; cp tmp/round.png out/各角度.png
$P - <<'P'
import sys; sys.path.insert(0,'tools')
from sheet import *
def M(m,v,H): i=Image.open('tmp/%s_%s.png'%(m,v)).convert('RGB'); return i.resize((int(i.width*H/i.height),H),Image.LANCZOS)
def R(v,H): i=ref(v,4); return i.resize((int(i.width*H/i.height),H),Image.LANCZOS)
h=['h0','h1','h2','h3']; col([lab(row([R(v,840) for v in h]),'参考 H_四视图'),lab(row([M('gray',v,840) for v in h]),'模型 灰模')],6).save('out/对照_四视图.png')
a=['s0','s1','s2','s3']; b=['t0','t1','t2','t3']
col([lab(row([R(v,620) for v in a+b]),'参考 H_拆分 / H_拆分_头顶俯仰'),lab(row([M('split',v,620) for v in a+b]),'模型 分色')],6).save('out/对照_拆分.png')
o=['r05','r01','r02','r04','r03']; col([lab(row([R(v,860) for v in o],6),'原图 05 / 01 / 02 / 04 / 03'),lab(row([M('toon',v,860) for v in o],6),'模型')],8).save('out/对照_原图.png')
row([M('wire',v,1008) for v in h]).save('out/布线.png')
P
/d/apps/freecad/bin/python.exe - <<'P'
import sys; sys.path.insert(0,'tools')
from sheet import *
R=lambda v:ref(v,2); f=lambda p:Image.open(p).convert('RGB').resize((800,840),Image.LANCZOS); h=['h0','h1','h2','h3']
col([lab(row([f('tmp/v1_%s.png'%v) for v in h]),'第一轮',28),lab(row([f('tmp/v2_%s.png'%v) for v in h]),'第二轮',28),lab(row([f('tmp/v3_%s.png'%v) for v in h]),'第三轮',28),lab(row([f('tmp/v4_%s.png'%v) for v in h]),'第四轮',28),lab(row([f('tmp/v5_%s.png'%v) for v in h]),'第五轮',28),lab(row([f('tmp/v6_%s.png'%v) for v in h]),'第六轮 垂坠',28),lab(row([f('tmp/v7_%s.png'%v) for v in h]),'第七轮 无风下垂',28),lab(row([f('tmp/v8_%s.png'%v) for v in h]),'第八轮 竖直',28),lab(row([f('tmp/v9_%s.png'%v) for v in h]),'第九轮 光滑',28),lab(row([f('tmp/gray_%s.png'%v) for v in h]),'第十轮 软化',28),lab(row([R(v) for v in h]),'参考 H_四视图',28)],6).save('out/前后对比.png')
P
bash sway.sh 火莉莉_头发.blend
bash tut.sh 火莉莉_头发.blend
