# 眼周脸面的平滑半径 R(方位角, 高)，给网页的眼区变形用；同时量各镜头角度下远侧轮廓落在哪个方位角
import os,sys; os.chdir('G:/Firelily_game/model3d/head'); sys.path[:0]=['.','tools','steps']
import numpy as np, feat
h=feat.Head(); E=feat.Eye(h); q=feat.pose(h,E,'e_closed'); V=q.V[np.unique(h.S.F[h.keep])]; V=V[(V[:,0]>0)&(V[:,1]>-30)]
ph=np.arctan2(V[:,0],V[:,1]); r=np.hypot(V[:,0],V[:,1]); z=V[:,2]
ey=(np.hypot((V[:,0]-82)/50,(z-162)/34)<1); m=(ph>.1)&(ph<1.35)&(z>85)&(z<265)&~((ph<.16)&(z<165)); 
A=lambda ph,z:np.stack([ph**i*((z-170)/80)**j for i in range(6) for j in range(4)],-1)
w=np.where(ey,.35,1.)[m]; 
for _ in range(3):
    c=np.linalg.lstsq(A(ph[m],z[m])*w[:,None],r[m]*w,rcond=None)[0]; res=A(ph[m],z[m])@c-r[m]; w=np.where(ey[m]&(np.abs(res)>1.5),.05,w)
print('残差',np.abs(res).mean().round(2),np.percentile(np.abs(res),[90,99,100]).round(2),'眼外',np.abs(res[~ey[m]]).max().round(2))
S=.29/428; J=np.array([(i,j) for i in range(6) for j in range(4)])
print('coef(px)',[round(float(x),3) for x in c])
P=np.linspace(.0,1.3,1301)
for zz in (240,205,175,160,140,120,100):
    R=A(np.clip(P,.12,9),np.full(1301,float(zz)))@c; print(zz,[(y,round(float(np.degrees(P[np.argmax(R*(R*np.sin(P+np.radians(y))*0+np.sin(P+np.radians(y))))])),1)) for y in (20,30,35,40,45,50,55,60,65,70)],'x40..',[int(R[int(a*1000)]*np.sin(a)) for a in (.2,.4,.6,.8,1.,1.2)])
for nm,p in (('内',(40,186)),('外',(123,152)),('尾',(130,145))): print(nm,np.degrees(np.arctan2(*p)))
L=feat.lash(h)[0]; print('睫毛 φ',np.degrees(np.arctan2(L[:,0],L[:,1])).min(),np.degrees(np.arctan2(L[:,0],L[:,1])).max(), 'r-R', (np.hypot(L[:,0],L[:,1])-A(np.arctan2(L[:,0],L[:,1]),L[:,2])@c).round(1)[2:166:12])
