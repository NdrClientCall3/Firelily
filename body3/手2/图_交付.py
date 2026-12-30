import sys; sys.path.insert(0,'G:/Firelily_game/model3d/body3/手2')
from 看手 import *
SC=.90; g_=lambda:mat('g',(.88,.88,.87))
VW['掌半小']=((0,.6,-.8),(1,0,0))
h=np.load('tmp/n7.npz')
# 1 灰模十个角度 + 指尖近景
sc=scene(); mesh(sc,'手',h['P'],h['F'],g_()); c=(h['P'].min(0)+h['P'].max(0))/2
for i,(v,I) in enumerate(zip(range(12),shoot(sc,['背','掌','拇侧','小侧','尖','背半','掌半','掌半小','背半小','虎口',((.35,-.35,.87),(1,0,-.3),(122,-8,-14),60),((0,-1,.05),(1,0,0),(66,-54,-32),52)],c,137,440,540,'tmp/g',save=False))): img.save(f'tmp/灰_{i}.png',I)
# 线框
wires(sc,h['P'],h['W'],.17,mat('l',(.03,.03,.03)))
for i,I in enumerate(shoot(sc,['背','掌','拇侧','背半',((0,0,1),(1,0,0),(110,-3,0),66),((0,-.9,-.45),(1,0,0),(42,-25,-15),80),((0,0,-1),(1,0,0),(60,0,0),70),((.35,-.35,.87),(1,0,-.3),(122,-8,-14),52)],c,140,640,720,'tmp/g',save=False)): img.save(f'tmp/线_{i}.png',I)
# 试弯
for n in ('握拳','捏','张开','扶边'):
    d=np.load(f'tmp/pose_{n}.npz'); sc=scene(); mesh(sc,'手',d['P'],d['F'],g_()); 
    if 'bP' in d.files: mesh(sc,'板',d['bP'],d['bF'],mat('板',(.80,.62,.42)),False)
    c=(d['P'].min(0)+d['P'].max(0))/2; w=165 if n=='张开' else 125
    for i,I in enumerate(shoot(sc,['背','掌','拇侧','掌半','尖下'],c,w,480,480,'tmp/g',save=False)): img.save(f'tmp/弯_{n}_{i}.png',I)
# 装在身体上
b=np.load('tmp/body.npz'); T=b['T']; sc=scene(); g=mat('b',(.80,.80,.79)); wm=mat('w',(.90,.92,.96)); sm=mat('s',(.5,.56,.68)); dk=mat('d',(.2,.2,.22)); wt=mat('e',(.86,.86,.86))
mesh(sc,'体',b['P'],b['F'],g); mesh(sc,'衣',b['衣P'],b['衣F'],wm); mesh(sc,'裤',b['裤P'],b['裤F'],sm)      # 带身体的图必须穿代用衣服
for k in b.files:
    if k.startswith('x_'): n=k[2:]; mesh(sc,n,b[k],b['f_'+n],wt if '眼白_' in n else dk)
X=(h['P']+[8,0,0])*SC+[571.5,-4.05,1183]; X=(np.c_[X,np.ones(len(X))]@T.T)[:,:3]; mesh(sc,'h',X,h['F'],g); mesh(sc,'h2',X*[-1,1,1],h['F'][:,::-1],g)
hc=X.mean(0)
I=shoot(sc,[((0,-1,0),(0,0,1)),((.55,-.83,.05),(0,0,1)),((1,0,0),(0,0,1))],(0,-10,790),1000,800,1340,'tmp/g',save=False); [img.save(f'tmp/比_{i}.png',a) for i,a in enumerate(I)]
I=shoot(sc,[((0,-1,0),(0,0,1),hc+[-30,0,70],290),((1,0,0),(0,0,1),hc+[0,10,70],290),((-.75,-.6,.15),(0,0,1),hc+[-20,0,70],290)],hc,290,600,670,'tmp/g',save=False); [img.save(f'tmp/比_近{i}.png',a) for i,a in enumerate(I)]
d=np.load('tmp/pose_张开.npz'); Q=(d['P']+[8,0,0])*SC; q=np.c_[Q[:,1]*-1,-Q[:,2],Q[:,0]]       # 手背朝镜头、指尖朝上，和脸同一比例并排
mesh(sc,'并',q+[205,-120,1283],d['F'],g); mesh(sc,'并2',np.c_[Q[:,1],Q[:,2],Q[:,0]]+[-205,-120,1283],d['F'],g)
I=shoot(sc,[((0,-1,0),(0,0,1))],(0,0,1420),640,1200,670,'tmp/g',save=False); img.save('tmp/比_脸.png',I[0])

# 和提炼版、原图并排用的几张大图
sc=scene(); mesh(sc,'手',h['P'],h['F'],g_()); c=(h['P'].min(0)+h['P'].max(0))/2
for i,I in enumerate(shoot(sc,['背','小侧','拇侧','背半小','掌半小',((0,.45,.89),(1,.28,0))],c,147,700,800,'tmp/g',save=False)): img.save(f'tmp/大_{i}.png',I)
