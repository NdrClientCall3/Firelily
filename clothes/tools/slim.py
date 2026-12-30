# 临时：按总监给的新尺寸把旧素体压窄，先试流程（正式素体到了就不用）
import numpy as np; d=dict(np.load('../tmp/body.npz')); v=d['v'].copy(); p=d['part']; x,z=v[:,0],v[:,2]
s=np.interp(z,[0,.45,.62,.70,.80,.87,.94,1.0,1.10,1.18,1.24],[1,1,.80,.77,.77,.76,.79,.81,.83,.93,1]); m=np.isin(p,(2,))|((p==1)&((np.abs(x)<.132)|(z<1.04)))
sh=np.interp(z,[.0,.45,.75],[0,-.004,-.020]); leg=np.isin(p,(6,7,8)); c=np.interp(z,[0,.453,.775],[.075,.0702,.082]); k=np.interp(z,[0,.45,.65],[1,1,.86])
v[m,0]=x[m]*s[m]; v[leg,0]=np.sign(x[leg])*(c[leg]+sh[leg]+(np.abs(x[leg])-c[leg])*k[leg]); d['v']=v; np.savez('../slim/body.npz',**d)
