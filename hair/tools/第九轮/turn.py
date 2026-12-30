# 转圈：合成灰模帧 -> mp4；或 sheet 看几张
import sys; from shade import *; import subprocess
os.makedirs('tmp/tf',exist_ok=True)
def fr(i,p): return model('tmp/turn/t','y%d_%d'%(-i*3,p),bg=.67)[0]
if sys.argv[1]=='sheet': save('tmp/turn.png',np.concatenate([np.concatenate([fr(i,p)[:,40:-40] for i in range(0,120,15)],1) for p in(0,25)],0))
elif sys.argv[1]=='few': save('tmp/turn.png',np.concatenate([fr(i,p)[:,40:-40] for i,p in ((0,25),(15,25),(30,25),(45,25),(60,25),(15,0),(45,0),(105,0))],1))
else:
    a,b=map(int,sys.argv[2:4])
    for j in range(a,b): f=fr(j%120,0 if j<120 else 25); g=np.full((720,720,3),.67,np.float32); g[:,120:600]=f; save('tmp/tf/%03d.png'%j,g)
