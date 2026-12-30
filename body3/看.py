# 看.py json 输出 样式...  灰模四视角（侧灯）+ 剪影
import sys; sys.path.insert(0,'G:/Firelily_game/model3d/body3/tools')
from ops import *
a=sys.argv[sys.argv.index('--')+1:]; m=M.load(a[0]); out=a[1]; mode=a[2]; sub=int(a[3]) if len(a)>3 else 1
C=(0,0,700); L='侧'
if mode=='全': show(m,[(v,C,740) for v in ('正','半侧','侧','背半侧','背')],out,W=520,H=1000,sub=sub,wire=False,ref=False,light=L)
if mode=='线': show(m,[(v,C,740) for v in ('正','半侧','侧','背半侧','背')],out,W=520,H=1000,sub=0,wire=True,ref=False)
if mode=='躯': show(m,[(v,(0,0,1010),640) for v in ('正','半侧','侧','背半侧','背')],out,W=520,H=560,sub=sub,wire=False,ref=False,light=L)
if mode=='躯线': show(m,[(v,(0,0,1010),640) for v in ('正','半侧','侧','背半侧','背')],out,W=520,H=560,sub=0,wire=True)
if mode=='肩': show(m,[(v,(60,0,1190),340) for v in ('正',(35,20),(60,0),(120,10),'背',(0,60))],out,W=640,H=440,sub=sub,wire=len(a)>4,cols=3,lw=.35,light=L)
if mode=='臂': show(m,[(v,(355,0,1185),560) for v in ('正','俯','背','仰')],out,W=1100,H=300,sub=sub,wire=len(a)>4,cols=1,ref=False,lw=.4,light=L)
if mode=='腿': show(m,[(v,(62,0,430),310) for v in ('正','侧','背',(-90,0),(35,0),(145,0))],out,W=360,H=900,sub=sub,wire=len(a)>4,ref=False,lw=.5,light=L)
if mode=='影': show(m,[(v,C,740) for v in ('正','半侧','侧','背半侧','背')],out,W=520,H=1000,sub=2,wire=False,ref=False,light='黑',color=(0,0,0),bg=(.9,.9,.9))
