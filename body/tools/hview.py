# 掌的大图：掌心、掌心半侧、拇指侧、小指侧、手背半侧、虎口（静止姿势）
import sys,json,numpy as np; sys.path.insert(0,'tools'); from pose import *
P0=R['P']; f=R['F']; keep=np.isin(R['part'],(4,5))&(P0[f][:,:,0].min(1)>0); O=hd[0]; nz=lambda v:v/np.linalg.norm(v)
A=lambda B,U:(lambda R_:[list(map(float,R_)),list(map(float,np.cross(B,R_))),list(map(float,B))])(nz(np.cross(U,B)))
V=[(-Nn,'a'),(nz(-Nn+Wr*.55),'b'),(Wr,'c'),(-Wr,'d'),(nz(Nn+Wr*.7),'e'),(nz(Wr-Nn*.35+D*.55),'f')]
np.savez('tmp/hv.npz',P_a=lbs({}),F=f[keep],part=R['part'][keep],mat=R['mat'][keep])
json.dump([dict(pose='a',axes=A(b,D),c=list(map(float,O+D*.055-Nn*.005)),wh=[.13,.16],pp=3600,out=f'tmp/hv_{n}.png') for b,n in V],open('tmp/hv.json','w'))
