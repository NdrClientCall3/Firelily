# 和提炼版同比例、同角度并排：手背、手背半侧、小指侧、掌心，再加拇指侧、掌心半侧
import sys; sys.path.insert(0,'G:/Firelily_game/model3d/body3/手2')
from 看手 import *
a=sys.argv[sys.argv.index('--')+1:]; h=np.load(a[0]); sc=scene(); mesh(sc,'手',h['P'],h['F'],mat('g',(.95,.95,.94)))
R=img.load('G:/Firelily_game/model3d/refs/手/手_提炼版.jpg'); I=[]
for v,(x,y),f in (('背',(0,0),0),(((0,-.42,.9),(1,0,0)),(0,1),0),('小侧',(3,0),0),('掌',(1,0),0),('拇侧',(2,0),1),(((0,.45,-.9),(1,0,0)),(1,1),1)):
    r=R[y*450:y*450+450,x*320:x*320+320]; r=img.resize(r[:,::-1] if f else r,810,576); m=shoot(sc,[v],(66,(h['P'][:,1].min()+h['P'][:,1].max())/2,(h['P'][:,2].min()+h['P'][:,2].max())/2),162,576,810,'tmp/g',save=False)[0]; I.append(np.concatenate([m,r],1))
img.save(a[1],np.concatenate([np.concatenate(I[:3],1),np.concatenate(I[3:],1)],0))

I=shoot(sc,['背',((0,-.42,.9),(1,0,0)),'小侧','掌'],(66,(h['P'][:,1].min()+h['P'][:,1].max())/2,-15),150,700,800,'tmp/g',save=False); img.save(a[1].replace('.png','_大.png'),np.concatenate([np.concatenate(I[:2],1),np.concatenate(I[2:],1)],0))
