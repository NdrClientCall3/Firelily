# 摆姿势（线性蒙皮），存成 npz。姿势：{骨:(轴,度)}，轴用静止时的世界方向
import numpy as np,os
H=os.path.dirname(os.path.abspath(__file__))+'/../'
R=np.load(H+'tmp/rig.npz',allow_pickle=False); BN=list(R['bones']); AXF=dict(zip(R['axn'],R['axv'])); hd=R['hand']
def rot(a,t):
    a=np.array(a,float); a/=np.linalg.norm(a); t=np.radians(t); K=np.array([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]]); return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
def mats(pose):
    M=[]
    for k,b in enumerate(BN):
        A=np.eye(4) if R['parent'][k]<0 else M[R['parent'][k]]; L=np.eye(4)
        for a,t in ([pose[b]] if b in pose and not isinstance(pose[b],list) else pose.get(b,[])):
            q=np.eye(4); q[:3,:3]=rot(a,t); L=L@q
        h=np.eye(4); h[:3,3]=R['head'][k]; hi=np.eye(4); hi[:3,3]=-R['head'][k]; M.append(A@h@L@hi)
    return np.array(M)
def lbs(pose,P=None,W=None):
    P=R['P'] if P is None else P; W=R['W'] if W is None else W; M=mats(pose); Q=np.c_[P,np.ones(len(P))]; return np.einsum('vb,bij,vj->vi',W,M,Q)[:,:3]
def flex(b,t): s=b[-1]; a=AXF[b[:-1]+'L']; return (a if s=='L' else a*[1,-1,-1],t)
def mirror(p): 
    o=dict(p)
    for b,v in p.items():
        if b[-1]=='L': o[b[:-1]+'R']=[(np.array(a,float)*[1,-1,-1],t) for a,t in (v if isinstance(v,list) else [v])]
    return o
D,Wr,Nn=hd[1],hd[2],hd[3]
def fist(ix=1,md=1,rg=1,lt=1,th=0,A=(75,95,55)):
    # 角度从伸直算起，减去静止已有的弯曲
    rest=dict(ix=(12,17,9),md=(15,20,11),rg=(18,22,12),lt=(20,22,12)); p={}
    for f,k in zip(('ix','md','rg','lt'),(ix,md,rg,lt)):
        for j in range(3): p[f+'%dL'%(j+1)]=flex(f+'%dL'%(j+1),A[j]*k-rest[f][j]*(1 if k>=0 else 0))
    return p
arm=lambda a,t:(a,t)
