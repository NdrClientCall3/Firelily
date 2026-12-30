# 量成品外宽，和原图 03 的目标比；再量离身体的最小空隙
import sys; sys.path.insert(0,'G:/Firelily_game/model3d/clothes/tools'); from lib import *; import skirt as sk
a=args(); s=np.load(R+f'tmp/{a[0]}_m.npz')['P']; d=np.load(R+f'tmp/{a[0]}.npz'); nb=np.unique(np.r_[d['id_F'].ravel(),d['id_B'].ravel()]); t=d['P'][nb]; k=np.load(R+f'tmp/{a[1]}_m.npz')['P']; b,_=sk.band()
W=lambda P,z,h=.004:P[np.abs(P[:,2]-z)<h][:,0]; w=lambda x:(x.max()-x.min())*1000; r=lambda P,q:np.array([[np.cos(q),np.sin(q)]])@P[:,:2].T
hem=d['P'][np.r_[d['id_F'][0],d['id_B'][0]]]; hk=k[k[:,2]<.625]; g=np.radians(12)
print('上衣腋下 z1.05 宽 %.0f（目标 214） 下摆宽 %.0f（236） 下摆高 %.3f..%.3f'%(w(W(t,1.05)),w(hem[:,0]),hem[:,2].min(),hem[:,2].max()))
print('裙腰宽 %.0f（208） 裙摆宽 %.0f、转 12 度看 %.0f（400） 裙长到 %.3f..%.3f'%(w(b[:,0]),w(hk[:,0]),np.ptp(r(hk,g))*1000,k[-288:,2].min(),k[-288:,2].max()))
clear(); T=tree(body((5,8))); X=np.load(R+f'tmp/{a[0]}_m.npz')['P']; kk=np.load(R+f'tmp/{a[1]}_m.npz')['P']
for n,P in(('上衣',X),('裙',kk)): D,_=sdist(T,P); print(n,'离身体最近 %.1f mm，陷进去的点 %d'%(np.abs(D).min()*1e3,(D<0).sum()))
