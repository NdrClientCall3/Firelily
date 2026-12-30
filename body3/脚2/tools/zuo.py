# 总流程：放样 -> 布线 -> 贴合 -> 趾甲 -> 存 steps/成.pkl 并出预览
import sys,pickle,numpy as np,rou,wang,cc,jia,gu; from 看肉 import sheet; from vk import *; from PIL import Image
P,F,tag,info=wang.build(); F=F[:,::-1] if wang.vol(P,F)<0 else F
foot=rou.Foot(); free=None
if '锁' in sys.argv:                                   # 只改二到五趾：其余点取上一版坐标，不动
    old=pickle.load(open('../steps/成_前版.pkl','rb')); O=old['P']; free=np.isin(tag,[2,4,8,16,6,12,24]); R=info['R36']
    for q,j0,j1 in((1,4,16),(2,4,16),(3,5,15)): free[R[q][j0:j1]]=True
    nt=np.array([v for rs,G in info['toe'][1:] for r in rs[1:] for v in r]+[v for rs,G in info['toe'][1:] for g in G for v in g]); Q=O.copy(); Q[nt]=P[nt]; P=Q
P=wang.fit(P,F,tag,info,foot,free=free)
if free is not None:                                   # 踝骨下方的凹影补深一点点（只压这两小块）
    P0=P.copy(); q=P[F]; nn=np.cross(q[:,2]-q[:,0],q[:,3]-q[:,1]); vn=np.zeros_like(P); [np.add.at(vn,F[:,i],nn) for i in range(4)]; vn/=np.linalg.norm(vn,axis=1,keepdims=True); vn*=np.sign((vn*(P-P.mean(0))).sum()); body=~np.isin(np.arange(len(P)),info['top'])
    for c,r in(((43,26,49),(13,9,7)),((46,-26,55),(13,9,7))): P-=vn*(1.0*np.exp(-(((P0-np.array(c))/np.array(r))**2).sum(1)*1.2)*body)[:,None]
    mv=np.linalg.norm(P-O,axis=1); s2=~free; print('锁住的点最大移动 mm（踝下除外）',mv[s2&(np.linalg.norm((P-O),axis=1)<1e-9)].size,'/',s2.sum(),'踝下最多',mv[s2].max().round(2))
FL=F.tolist(); X1,G1=cc.subdiv(FL,P); X,G=cc.subdiv(G1,X1)
# 相邻趾穿插检查：趾 j 的细分点落在趾 i 的体内多深
own=cc.subdiv(*(lambda a:(a[1],a[0]))(cc.subdiv(FL,np.eye(len(P)))))[0].argmax(1); tg=tag[own]
for i in range(4):
    a=X[tg==(1<<i)]; b=X[tg==(1<<(i+1))]; print('趾',i+1,i+2,'最深穿插',round(-min(foot.toe[i+1](a).min(),foot.toe[i](b).min()),2))
N=jia.nails(foot); pickle.dump(dict(P=P,F=F,tag=tag,info=info,nails=N,toe=rou.TOE),open('../steps/成.pkl','wb')); print('皮肤面',len(F),'甲面',sum(len(n[1]) for n in N),'最低',X[:,2].min().round(3),'长',np.ptp(X[:,0]).round(1),'宽',np.ptp(X[X[:,0]>120][:,1]).round(1))
X,G=cc.subdiv(G,X); NA=[]
for V,Fn,_ in N: V1,g=cc.subdiv(Fn.tolist(),V); V1,g=cc.subdiv(g,V1); NA.append(actor(norm(pd(gu.W(V1),g),70),(.80,.80,.80)))
sheet(X,np.array(G),'../steps/'+sys.argv[1],extra=NA)
s=Stage([actor(norm(pd(gu.W(X),np.array(G))))]+NA,(.66,.66,.66)); d=np.degrees(gu.PHI); c=gu.W([178,4,8])
I=[Image.fromarray(s.shot(*v)) for v in((d,12,c,60,900,620),(d+45,30,c,75,900,620),(d-50,28,c,75,900,620),(d,70,c,75,900,620))]; o=Image.new('RGB',(1805,1245)); [o.paste(im,((k%2)*905,(k//2)*625)) for k,im in enumerate(I)]; o.save('../steps/'+sys.argv[1]+'_趾.jpg',quality=90)
