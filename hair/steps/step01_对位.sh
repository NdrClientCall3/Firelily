cd /g/Firelily_game/model3d/hair; export PYTHONIOENCODING=utf8 PYTHONUTF8=1
/d/apps/blender/blender.exe -b ../head/火莉莉_头.blend --python tools/wb.py -- gray tmp/a h0,h1,h2,h3,t0,t1,t2,t3,r05,r02,r01,r04,r03 1.5 2>&1 | grep -iE "error|line "
/d/apps/freecad/bin/python.exe - <<'P'
import sys; sys.path.insert(0,'tools')
from sheet import *
def bl(v,k=1.5,H=None):
    r=ref(v,k); m=Image.open('tmp/a_%s.png'%v).convert('RGB').resize(r.size); o=Image.blend(r,m,.45)
    if H: o=o.resize((int(o.width*H/o.height),H))
    return o
col([row([bl(v) for v in ('h0','h1','h2','h3')]),row([bl(v) for v in('t0','t1','t2','t3')]),row([bl(v,1.5,630) for v in ('r05','r02','r01','r04','r03')])]).save('steps/step01_对位.png')
P
