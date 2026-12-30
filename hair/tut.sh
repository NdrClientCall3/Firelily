# 第 5、8 步和教程同角度并排 -> steps/step05_劈尖_教程对照.png, steps/step08_内层短发_教程对照.png
cd /g/Firelily_game/model3d/hair; B=/g/Firelily_game/model3d/hair/tools/bl1.sh; S=${1:-tmp/w.blend}
$B -b $S --python tools/only.py -- 短发_1,短发_2,短发_3,短发_4,短发_5,短发_6,短发_垫,衬底 tmp/tu8 145_5,90_0,180_0 1.6 head 2>&1 | grep -iE "error|line " &
$B -b $S --python tools/only.py -- 侧右_宽,后右_1,后右_2,鬓右 tmp/tu5 90_0,120_0 2 2>&1 | grep -iE "error|line " &
$B -b $S --python tools/only.py -- 侧,后,鬓,短发,衬底,刘海,头顶,头带,耳后 tmp/tu5b 155_0,90_0 1.6 head 2>&1 | grep -iE "error|line " & wait
/d/apps/freecad/bin/python.exe - <<'P'
import sys,glob; sys.path.insert(0,'tools')
from sheet import *
H=560; f=lambda i:i.resize((int(i.width*H/i.height),H),Image.LANCZOS); O=lambda p:f(Image.open(p).convert('RGB'))
def st(n,cols,i): im=Image.open('../study/%s.jpg'%n).convert('RGB'); w=im.width/cols; h=im.height/3; r,c=divmod(i,cols); return f(im.crop((int(c*w),int(r*h),int((c+1)*w)-4,int((r+1)*h)-(50 if cols==5 else 2))))
def tu(a,b): im=Image.open(glob.glob('../study/头发/%04d-*.jpg'%a)[-1]).convert('RGB'); r,c=divmod((b-a)//60,3); w=im.width/3; h=im.height/4; return f(im.crop((int(c*w),int(r*h),int((c+.8)*w),int((r+.96)*h))))
col([lab(row([st('hair_steps',4,1),st('hair_overview',5,3),st('hair_steps',4,4),st('hair_overview',5,4)],4),'教程 BV1rB4y187hi 20/32/53/41 秒',24),lab(row([O('tmp/tu8_145_5.png'),O('tmp/tu8_90_0.png'),O('tmp/tu5b_155_0.png'),O('tmp/tu8_180_0.png')],4),'我们：内层短发 / 外层压上去之后',24)],6).save('steps/step08_内层短发_教程对照.png')
col([lab(row([tu(3360,3780),tu(3360,3900),tu(4080,4680),tu(4080,4620)],4),'教程 BV1HFug6xEzc 3780/3900/4680/4620 秒',24),lab(row([O('tmp/tu5b_90_0.png'),O('tmp/tu5_90_0.png'),O('tmp/tu5_120_0.png')],4),'我们：宽片末端劈尖',24)],6).save('steps/step05_劈尖_教程对照.png')
P
