# 手近看：指尖、指节、指缝、虎口、掌心
import sys,json,numpy as np; sys.path.insert(0,'tools'); from pose import *
P0=R['P']; f=R['F']; keep=np.isin(R['part'],(4,5))&(P0[f][:,:,0].min(1)>0); O=hd[0]
hp=lambda b,e:R['head'][BN.index(b)]*(1-e)+R['tail'][BN.index(b)]*e
nz=lambda v:v/np.linalg.norm(v)
A=lambda B,U:(lambda R_:[list(map(float,R_)),list(map(float,np.cross(B,R_))),list(map(float,B))])(nz(np.cross(U,B)))
V=[('指尖',nz(Nn+Wr*.45-D*.15),D,hp('md3L',.6),.055),('指节',nz(Nn+Wr*.35),D,hp('md2L',.4),.075),('指缝',nz(Nn*.8-D*-.55+Wr*.1),D,hp('md1L',.30)*.5+hp('ix1L',.3)*.5,.070),('虎口',nz(Wr*.75+Nn*.6),D,hp('th2L',.1)*.55+hp('ix1L',0)*.45,.095),('掌心',-Nn,D,O+D*.045,.115),('拇指',nz(Wr+Nn*.35),D,hp('th3L',.3),.065)]
np.savez('tmp/near.npz',P_a=lbs({}),F=f[keep],part=R['part'][keep],mat=R['mat'][keep])
json.dump([dict(pose='a',axes=A(b,u),c=list(map(float,c)),wh=[w,w],pp=560/w,out=f'tmp/n_{n}.png') for n,b,u,c,w in V],open('tmp/near.json','w',encoding='utf8'))
