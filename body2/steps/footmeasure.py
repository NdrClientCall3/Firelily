import sys,numpy as np,math; sys.path.insert(0,'tools'); import cc
d=np.load('tmp_a/%s_脚.npz'%sys.argv[1],allow_pickle=True); X=d['P'].astype(float); G=[list(map(int,f)) for f in d['F']]; n=len(G)
for _ in range(2): X,G=cc.subdiv(G,X)
TH=math.radians(7); x,y=X[:,0]*1e3-65,X[:,1]*1e3-19; u=x*math.cos(TH)+y*math.sin(TH); f=43+x*math.sin(TH)-y*math.cos(TH); z=X[:,2]*1e3
print('面',n,'脚长 %.0f'%np.ptp(f),'前掌宽 %.0f 中段 %.0f 跟 %.0f'%(np.ptp(u[(f>120)&(f<145)]),np.ptp(u[(abs(f-85)<5)&(z<30)]),np.ptp(u[(f<45)&(z<35)])))
print('贴地 跟 %.1f 前掌 %.1f 外侧中段 %.1f 内侧弓顶 %.1f'%(z[f<45].min(),z[(f>120)&(f<150)].min(),z[(abs(f-88)<10)&(u>20)].min(),z[(abs(f-88)<8)&(u<-8)&(u>-19)].min()))
T={1:(-20.5,198,-22,157),2:(-2,195.5,-3.5,161),3:(11,188,9.5,157),4:(23,178.5,21.5,150),5:(32,167,31.5,142)}; o=[]
for k,(tu,tf,ru,rf) in T.items():
    cu,cf=tu+(ru-tu)*.25,tf+(rf-tf)*.25; m=(abs(f-cf)<5)&(abs(u-cu)<(12.5 if k==1 else 7)); o.append('%d 宽%.0f 肚离地%.1f'%(k,np.ptp(u[m]),z[m].min()))
print('趾',' | '.join(o)); print('宽 '+' '.join('z%d %.0f'%(h,np.ptp(u[(abs(z-h)<3)&(f<75)])) for h in(96,85,68,57,40)))
print('内踝最突 z %.0f 外踝最突 z %.0f'%(*[z[i] for i in(np.where((z>48)&(z<85)&(f<75))[0][np.argmin(u[(z>48)&(z<85)&(f<75)])],np.where((z>45)&(z<80)&(f<70))[0][np.argmax(u[(z>45)&(z<80)&(f<70)])])],))
