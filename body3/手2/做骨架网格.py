import sys; sys.path.insert(0,'G:/Firelily_game/model3d/body3/手2'); import numpy as np, 解剖 as A, 骨头
ang={}
for k,v in A.XR.items():
    a,b=A.px(v[1]),A.px(v[2]); ang[k]=np.degrees(np.arctan2(b[1]-a[1],b[0]-a[0]))
print({k:round(v,1) for k,v in ang.items()})
flat=A.rays({k:(0,0,0) for k in '食中无小'},{k:ang[k] for k in '食中无小'},dict(yaw=float(np.degrees(np.arctan2(*(A.px(A.XR['拇'][1])-A.px(A.XR['拇'][0]))[::-1]))),pit=6,nail=(-.1,-.5,.85),f=(-6,0)))
np.savez('tmp/bones.npz',平=np.array([(p,f) for n,p,f in 骨头.bones(flat)],dtype=object),静=np.array([(p,f) for n,p,f in 骨头.bones(A.rays())],dtype=object))
