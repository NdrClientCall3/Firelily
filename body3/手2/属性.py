# 点属性（红晕 _BL、明暗偏置 _SB）、细线、关节表，和网格、权重一起打包给 Blender
import sys; sys.path.insert(0,'G:/Firelily_game/model3d/body3/tools')
import numpy as np, json, 塑形, 解剖 as A, 骨头, cc
from 权重 import Rig,NAME,sub2
from 塑形 import SC,RX
from scipy.spatial import cKDTree
r=Rig(); H=r.H; X=r.X; n=len(X); BL=np.zeros(n); SB=np.full(n,.5); ga=lambda c,s:np.exp(-(np.linalg.norm(X-np.array(c),axis=1)/s)**2); up=lambda v:np.maximum(BL,v)
S=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1)); tag=np.array(r.tag+['甲']*(n-len(r.tag)))
def sk(k,s,th): g=H.f[k]; return g.pt(s,np.radians(th))
for k in '食中无小拇':
    g=H.f[k]; sj,q=g.loc(X); u=sj+q[:,0]; near=np.hypot(q[:,1],q[:,2])<11; own=(tag==k); b=getattr(g,'b',0)
    BL=up(np.where(own,.52*S((u-(g.L-6.5))/9.5),0)); BL=up(.36*ga(sk(k,g.c[1],90),4.6)*own if k!='拇' else .34*ga(sk(k,g.c[1],90),7))
    BL=up((.20 if k!='拇' else .32)*ga(sk(k,g.c[2],90),4.0)*own)
    if k!='拇': BL=up(.30*ga(g.pt(b,np.radians(90)),7.0)); BL=up(.26*ga(H.R[k][0][1]+H.R[k][1][1][:,0]*7-H.R[k][1][1][:,2]*11,7.0))
t=H.R['拇'][0]; BL=up(.36*ga(t[0]*.45+t[1]*.55+np.array([.05,.55,-.83])*15,13)); BL=up(.32*ga((30,19,-18),13)); BL[tag=='甲']=.25
SB-=.045*ga((42,2,-16),13); SB[tag=='甲']=.56
for a,b in ('食中','中无','无小'):                                 # 指缝里压一点
    ga_,gb=H.f[a],H.f[b]; m=(ga_.C[int((ga_.b+(ga_.c[1]-ga_.b)*.45)/.4)]+gb.C[int((gb.b+(gb.c[1]-gb.b)*.45)/.4)])/2; SB-=.05*ga(m,5)
# ---- 细线：贴在细分后的皮肤上
Y,G=cc.subdiv([list(map(int,f)) for f in r.F[r.mat==0]],X[:r.ns]); 
for _ in range(2): Y,G=cc.subdiv(G,Y)
G=np.array(G); fn=np.cross(Y[G[:,2]]-Y[G[:,0]],Y[G[:,3]]-Y[G[:,1]]); N=np.zeros_like(Y); [np.add.at(N,G[:,i],fn) for i in range(4)]; N/=np.linalg.norm(N,axis=1,keepdims=True); T=cKDTree(Y)
def on(p,it=1):
    d,i=T.query(p,k=6); w=1/(d+1e-3); w/=w.sum(1,keepdims=True); c=(Y[i]*w[...,None]).sum(1); m=(N[i]*w[...,None]).sum(1); m/=np.linalg.norm(m,axis=1,keepdims=True); return p-m*((p-c)*m).sum(1,keepdims=True),m
LP,LF=[],[]
def tube(P,rad,k=6):
    P,m=on(np.array(P)); 
    for _ in range(2): P[1:-1]=(P[:-2]+2*P[1:-1]+P[2:])/4
    P,m=on(P); P=P+m*.03; q=len(P); tn=np.gradient(P,axis=0); tn/=np.linalg.norm(tn,axis=1,keepdims=True); s=np.cross(m,tn); b0=len(LP); w=np.sin(np.linspace(.06,np.pi-.06,q))**.6*rad
    for i in range(q):
        for a in np.arange(k)*2*np.pi/k: LP.append(P[i]+s[i]*np.cos(a)*w[i]+m[i]*np.sin(a)*w[i]*.6)
    for i in range(q-1):
        for j in range(k): LF.append([b0+i*k+j,b0+i*k+(j+1)%k,b0+(i+1)*k+(j+1)%k,b0+(i+1)*k+j])
def arc(k,s,a0,a1,bow,rad,m=15): tube([sk(k,s+bow*np.sin(np.pi*i/(m-1)),a0+(a1-a0)*i/(m-1)) for i in range(m)],rad)
for k in '食中无小': g=H.f[k]; arc(k,g.c[1]-.5,122,58,-.9,.20); arc(k,g.c[1],-52,-128,.5,.20); arc(k,g.c[2],-58,-122,.4,.17)
g=H.f['拇']; arc('拇',g.c[2]-.4,118,62,-.9,.21); arc('拇',g.c[2],-55,-125,.5,.20)
from scipy.interpolate import PchipInterpolator as Pc
def palm(pts,rad):
    p=np.array(pts,float); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; from scipy.interpolate import CubicSpline as CS; q=CS(s,p)(np.linspace(0,s[-1],40)); q=np.c_[q,np.full(40,-30.)]
    m=(np.abs(N[:,2])>.25)&(N[:,2]<0); t2=cKDTree(Y[m][:,:2]); _,i=t2.query(q[:,:2]); q[:,2]=Y[m][i,2]; tube(q,rad)
palm([(50.5,-20.5),(45,-12.5),(34,-6.0),(20,-5.0)],.24); palm([(48.5,-15.5),(44,-4.5),(37.5,6.5)],.20); palm([(47.5,18.5),(49.5,8.5),(54.5,-.5),(60,-6.5)],.22)
OFF=np.array([571.5-RX*SC,-4.05,1183.]); tr=lambda P:(np.asarray(P)*SC+OFF)/1000
B=[]; J={}
for k in '食中无小拇':
    Jn,Fr=r.R[k]; o=0 if k=='拇' else 1; nm={'食':'ix','中':'md','无':'rg','小':'lt','拇':'th'}[k]
    for i in range(3): J[f'{nm}{i+1}L']=dict(head=tr(Jn[i+o]).tolist(),tail=tr(Jn[i+o+1]).tolist(),up=Fr[i+o][:,2].tolist(),parent='handL' if i==0 else f'{nm}{i}L')
J['handL']=dict(head=tr([0,0,0]).tolist(),tail=tr(r.R['中'][0][1]).tolist(),up=[0,0,1],parent=None)
bn=['handL']+[f'{q}{i}L' for q in('ix','md','rg','lt','th') for i in(1,2,3)]
bones=[(n_,tr(p).tolist(),f) for n_,p,f in 骨头.bones(r.R)]
json.dump(dict(P=tr(X).tolist(),F=r.F.tolist(),mat=r.mat.tolist(),BL=np.clip(BL,0,1).tolist(),SB=np.clip(SB,0,1).tolist(),W=r.W.tolist(),bn=bn,J=J,LP=tr(LP).tolist(),LF=LF,bones=bones),open('tmp/final.json','w'))
print('细线面',len(LF),'BL',BL.max().round(2),'SB',SB.min().round(2),SB.max().round(2))
