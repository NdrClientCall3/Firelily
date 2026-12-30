# python 图25.py 名：侧面轮廓叠图、横截面
import sys,numpy as np; from PIL import Image; import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
plt.rcParams['font.sans-serif']=['Microsoft YaHei']; plt.rcParams['axes.unicode_minus']=False; H=__file__.replace('\\','/').rsplit('/',2)[0]+'/'; N=sys.argv[1]
im=np.asarray(Image.open(H+'参考/参考_侧.png').convert('L')).astype(float); sc=1.6/(2380-42); L=[]
for y in range(520,2100):
    r=im[y]; bg0,bg1=np.median(r[5:120]),np.median(r[-120:-5]); bg=np.interp(np.arange(len(r)),[60,len(r)-60],[bg0,bg1]); m=np.abs(r-bg)>9; k=np.convolve(m,np.ones(5),'same')>=4; x=np.where(k)[0]; x=x[(x>200)&(x<760)]
    if len(x)>20: L.append(((2375-y)*sc,x.min()*sc*1000,x.max()*sc*1000))
L=np.array(L); med=lambda a:np.array([np.median(a[max(0,i-6):i+7]) for i in range(len(a))]); L[:,1]=med(L[:,1]); L[:,2]=med(L[:,2])
def body(f):
    d=np.load(H+f'tmp/{f}_面.npz'); return d
def prof(P,zs,w=.006): return np.array([[P[np.abs(P[:,2]-z)<w][:,1].min()*1000,P[np.abs(P[:,2]-z)<w][:,1].max()*1000] if (np.abs(P[:,2]-z)<w).sum()>4 else [np.nan]*2 for z in zs])
A,B=body('旧'),body(N); zs=np.arange(.50,1.30,.004); C={}
for k,d in(('旧',A),('新',B)):
    P=d['P'][d['arm']<-.5]; P=P[(np.abs(P[:,0])<.135)&~((P[:,2]<.86)&(np.abs(P[:,0])>.125))]; C[k]=prof(P,zs); G=np.concatenate([d['衣'][np.abs(d['衣'][:,0])<.10],d['裤'],P]); C[k+'衣']=prof(G,zs)
i=np.argmin(abs(L[:,0]-.80)); rb=np.interp(.80,L[::-1,0],L[::-1,2]); off=np.nanmax(C['新衣'][np.abs(zs-.80)<.01,1])-rb       # 按臀的最后点对齐
fig,ax=plt.subplots(1,3,figsize=(17,11),sharey=True); g,b,o='#8a8a8a','#1f5fa8','#d2691e'
def ln(a,c,col,lab,ls='-',lw=2): a.plot(c[:,0],zs,color=col,ls=ls,lw=lw,label=lab); a.plot(c[:,1],zs,color=col,ls=ls,lw=lw)
def rf(a): a.fill_betweenx(L[:,0],L[:,1]+off,L[:,2]+off,color='#dcdcdc',label='参考（穿衣）')
rf(ax[0]); ln(ax[0],C['旧衣'],o,'之前（穿代衣）'); ax[0].set_title('之前 和 参考'); rf(ax[1]); ln(ax[1],C['新衣'],b,'现在（穿代衣）'); ax[1].set_title('现在 和 参考')
ln(ax[2],C['旧'],o,'之前（身体）',lw=1.6); ln(ax[2],C['新'],b,'现在（身体）'); ax[2].set_title('身体本身：之前 和 现在')
for a in ax: a.set_aspect('equal') if 0 else None; a.set_xlim(-150,150); a.set_xlabel('毫米（左边是前）'); a.grid(alpha=.3); a.legend(loc='lower left')
ax[0].set_ylabel('高（米）'); ax[0].set_ylim(.50,1.30)
for a in ax: a.set_box_aspect(800/300)
def at(c,z,s): return np.interp(z,zs,c[:,s])
w=(zs>.90)&(zs<1.02); 
for z,t in((1.115,'胸廓最前'),(.965,'腰窝'),(.80,'臀')): ax[2].annotate(f"{t}  厚 {at(C['旧'],z,1)-at(C['旧'],z,0):.0f} → {at(C['新'],z,1)-at(C['新'],z,0):.0f}",(at(C['新'],z,1),z),(12,0),textcoords='offset points',fontsize=10,va='center')
plt.tight_layout(); plt.savefig(H+'out/2_侧面轮廓叠图.png',dpi=90); plt.close()
for k in('旧','新','旧衣','新衣'): c=C[k]; hb=np.nanmax(c[(zs>.76)&(zs<.84),1]); lb=np.nanmin(c[(zs>.92)&(zs<1.02),1]); print(k,'臀',hb.round(1),'腰窝',lb.round(1),'差',(hb-lb).round(1))
hr=np.interp([.95,.80,.83],L[::-1,0],L[::-1,2]); print('参考 臀-腰窝',(max(hr[1:])-L[(L[:,0]>.92)&(L[:,0]<1.02),2].min()).round(1))
def cutz(d,z):
    P,F=d['P'],d['F']; f=F[(d['arm'][F]<-.5).all(1)] if z>1.0 else F; q=P[f]; m=(q[:,:,2].min(1)<z)&(q[:,:,2].max(1)>=z); q=q[m]; S=[]
    for t in q:
        x=[]
        for i in range(4):
            a,b=t[i],t[(i+1)%4]
            if (a[2]<z)!=(b[2]<z): u=(z-a[2])/(b[2]-a[2]); x.append(a+(b-a)*u)
        if len(x)==2: S.append(np.array(x)[:,:2]*1000)
    S=np.array(S); return S[(np.abs(S[:,:,0])<140).all(1)]
from matplotlib.collections import LineCollection as LC
Z=[(1.16,'肩胛上部'),(1.115,'胸廓最前'),(1.05,'肋下段'),(.965,'腰窝'),(.89,'小腹、骶上'),(.80,'胯'),(.70,'大腿根'),(.62,'大腿')]; fig,ax=plt.subplots(2,4,figsize=(17,8.4))
for a,(z,t) in zip(ax.flat,Z):
    for d,col,lw,lab in((A,o,1.3,'之前'),(B,b,2.2,'现在')): a.add_collection(LC(cutz(d,z),colors=col,linewidths=lw,label=lab))
    a.set_xlim(-140,140); a.set_ylim(100,-120); a.set_ylim(-120,100); a.invert_yaxis(); a.set_aspect('equal'); a.grid(alpha=.3); a.set_title(f'{t}  z {z}'); a.axhline(0,color='#bbb',lw=.6)
ax[0,0].legend(loc='upper right'); fig.suptitle('横截面（毫米，从上往下看；图的上方是前面）'); plt.tight_layout(); plt.savefig(H+'out/5_横截面.png',dpi=90)
