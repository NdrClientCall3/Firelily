import sys; sys.path.insert(0,'G:/Firelily_game/model3d/body3/tools')
from ops import *
a=sys.argv[sys.argv.index('--')+1:]; m=M.load(a[0]); P,F=m.data(); out=a[1]; w=len(a)>2
S=np.array([90,8,1194.]); D=np.array([math.cos(math.radians(62)),0,-math.sin(math.radians(62))])
r=P-S; t=r@D; d=np.linalg.norm(r-t[:,None]*D,axis=1); arm=(t>14)&(((d<60)&(P[:,0]>50)&~((P[:,2]>1070)&(P[:,0]<103-(1194-P[:,2])*.0)&(d>38)))|((t>330)&(P[:,0]>165)))
def cut(mask):
    k=np.cumsum(mask)-1; return P[mask],[[int(k[i]) for i in f] for f in F if mask[f].all()]
A=cut(arm); show(A,[(v,(215,-8,960),300) for v in ('正','侧','背',(-90,0))],out+'_臂',W=430,H=860,sub=1,wire=w,ref=False,head=False,light='侧',lw=.35)
L=cut((P[:,2]<800)&(P[:,0]<140)); show(L,[(v,(64,0,420),345) for v in ('正','侧','背',(-90,0))],out+'_腿',W=430,H=960,sub=1,wire=w,ref=False,head=False,light='侧',lw=.45)
