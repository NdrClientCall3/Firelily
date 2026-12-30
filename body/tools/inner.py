# 手内侧两格：只留这只手和前臂，不然被身体挡住
import json,numpy as np,sys; sys.path.insert(0,'tools'); from pose import *
f=R['F']; keep=np.isin(R['part'],(4,5))&(R['P'][f][:,:,0].min(1)>0); np.savez('tmp/in.npz',P_a=R['P'],F=f[keep],part=R['part'][keep],mat=R['mat'][keep])
json.dump([dict(pose='a',yaw=y,c=[.32,-.07,.77],wh=[.16,.24],pp=2300,out=f'tmp/o_h{i}.png') for i,y in((2,-90),(6,-35))],open('tmp/in.json','w'))
