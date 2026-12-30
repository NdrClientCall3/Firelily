# 按特征点反推原图 05、01、02 的相机（含歪头）-> tools/cams_ref.json
import numpy as np, json, feat, sys
from scipy.optimize import least_squares
h=feat.Head(); E=feat.Eye(h); V,F,s=feat.lash(h); tip=V[np.argmax(V[:,0])]; ir=E.disc(np.zeros(1),np.zeros(1))[0]; sk=lambda u,v:np.array([u-207.5,float(h.skin(u-207.5,600-v)),600-v])
m=lambda p:p*np.array([-1,1,1]); lb=h.P[[i for i,x in enumerate(h.n) if x=='o6'][0]]
L=dict(irL=ir,irR=m(ir),tipL=tip,tipR=m(tip),nose=sk(207.5,489),mouth=sk(207.5,537.5),mL=sk(221,538),chin=np.array([0,178.,2.]),lobeL=lb)
IM={'r05':('05_hoodie_avatar.png',dict(irR=(232,313),irL=(355,346),tipL=(404,355),tipR=(187,289),nose=(237.5,369),mL=(245,417),lobeL=(410,448)),-35),
 'r02':('02_box_letter.png',dict(irR=(317,180),irL=(388.5,174),tipR=(292,178),tipL=(418,168.5),nose=(347,202),mouth=(355,226.5),chin=(357,259)),5),
 'r01':('01_peek.png',dict(irR=(101.5,161.),irL=(154,161.),tipR=(83.5,157.5),tipL=(172.5,157.5),nose=(127.5,179),mouth=(127.5,195),chin=(127.5,213)),0)}
def proj(q,X):
    y,p,r,sc,u0,v0=q; t,p,r=np.radians([y,p,r]); a=np.array([np.cos(t),np.sin(t),0]); d=np.array([-np.sin(t),np.cos(t),0]); up=np.array([0,0,1])*np.cos(p)-d*np.sin(p); a,up=a*np.cos(r)+up*np.sin(r),up*np.cos(r)-a*np.sin(r); return np.stack([u0+sc*X@a,v0-sc*X@up],1)
o={}
for k,(f,P,y0) in IM.items():
    X=np.array([L[n] for n in P]); U=np.array(list(P.values()),float); sc=np.ptp(U[:,0])/200
    r=least_squares(lambda q:np.r_[(proj(q,X)-U).ravel()/sc,(q[1])*.15],[y0,0,0,sc,U[:,0].mean(),U[:,1].mean()+130*sc],x_scale=[10,10,10,.1,10,10],loss='soft_l1'); q=r.x
    o[k]=dict(img=f,yaw=q[0],pitch=q[1],roll=q[2],scale=q[3],u0=q[4],v0=q[5]); print(k,np.round(q,2),{n:tuple(np.round((a-b)/sc,1)) for n,a,b in zip(P,proj(q,X),U)})
json.dump(o,open('tools/cams_ref.json','w'),indent=1)
