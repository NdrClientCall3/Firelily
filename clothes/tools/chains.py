# 裙片、领后片、飘带的骨链（和 hair/bones.json 同一格式，hair.js 直接能读）。形状从定稿网格量，换身体自动跟着变。
# 裙：12 条 × 3 节，挂 hips；飘带：2 条 × 3 节，领后片：3 条 × 2 节，挂 chest
import numpy as np, json
import fit, skirt as sk
R_='G:/Firelily_game/model3d/clothes/'
NS=12; SEG=(0,.25,.625,1.)                       # 裙长上的分节：腰、搭到大腿处、中段、摆
def ang(P,c): return np.arctan2(P[:,0]-c[0],-(P[:,1]-c[1]))
def blendseg(t,cuts,soft=.36):
    """沿长度 t 分给各节的权重，交界处渐变，每点最多两节"""
    n=len(cuts)-1; W=np.zeros((len(t),n)); 
    for i in range(n): W[:,i]=((t>=cuts[i])|(i==0))&((t<cuts[i+1])|(i==n-1))
    for i in range(1,n):
        h=soft*min(cuts[i]-cuts[i-1],cuts[i+1]-cuts[i]); k=np.abs(t-cuts[i])<h; s=np.clip((t[k]-cuts[i]+h)/(2*h),0,1); s=s*s*(3-2*s); W[k]=0; W[k,i-1]=1-s; W[k,i]=s
    return W
def skirt_chains(P):
    nc=len(P)//(sk.NR+1); I=np.arange(len(P)).reshape(-1,nc); c=np.array(fit._h['c'],float); out=[]
    for k in range(NS):
        a0=2*np.pi*k/NS; pts=[]
        for t in SEG:
            r=t*sk.NR; i=min(int(r),sk.NR-1); q=P[I[i]]*(1-r+i)+P[I[i+1]]*(r-i); d=(ang(q,c)-a0+np.pi)%(2*np.pi)-np.pi; w=np.clip(1-np.abs(d)/(np.pi/NS*1.3),0,1); w/=w.sum(); rr=(w*np.linalg.norm(q[:,:2]-c,axis=1)).sum(); pts.append((c[0]+rr*np.sin(a0),c[1]-rr*np.cos(a0),(w*q[:,2]).sum()))
        out.append(np.array(pts))
    return out
def skirt_weights(P):
    """每点 → {骨: 权重}：左右两条链 × 上下两节，最多 4 根"""
    nc=len(P)//(sk.NR+1); t=(np.arange(len(P))//nc)/sk.NR; c=np.array(fit._h['c'],float); u=(ang(P,c)/(2*np.pi/NS))%NS; k=np.floor(u).astype(int)%NS; f=u-np.floor(u); f=f*f*(3-2*f); S=blendseg(t,SEG); names=[f'sk_{i:02d}_{j+1}' for i in range(NS) for j in range(3)]; W=np.zeros((len(P),len(names)),'f'); r=np.arange(len(P))
    for j in range(3): W[r,k*3+j]+=S[:,j]*(1-f); W[r,(k+1)%NS*3+j]+=S[:,j]*f
    return names,W
def tie_chains(BW):
    """飘带：中线分三节"""
    o={}
    for s in 'LR': G=BW['飘带'+s][0].reshape(17,13,3); m=G[:,6]; o[s]=np.array([m[0],m[5],m[10],m[16]])
    return o
def flap_chains(CP,CI):
    """领后片：左、中、右三条，从肩线后面到下沿"""
    G=CP[CI]; mid=(G.shape[0]-1)//2; o=[]; x_=G[mid-16:mid+17,-1,0]; w=np.abs(x_).max()*.86
    for x0 in(-w,0.,w):
        i=mid-16+int(np.argmin(np.abs(x_-x0))); e=G[i,-1]; top=np.array((x0*.92,0,e[2]+.066)); q=G.reshape(-1,3); k=(np.abs(q[:,0]-top[0])<.014)&(np.abs(q[:,2]-top[2])<.012)&(q[:,1]>0); top[1]=q[k,1].mean() if k.any() else e[1]-.02; o.append(np.array([top,top*.5+e*.5+(0,.002,0),e]))
    return o
web=lambda p:[round(float(p[0]),5),round(float(p[2]),5),round(float(-p[1]),5)]; bl=lambda p:[round(float(x),5) for x in p]
def node(n,pa,a,b): return dict(name=n,parent=pa,blender=dict(head=bl(a),tail=bl(b)),web=dict(head=web(a),tail=web(b)))
def make(SP,BW,CP,CI,body,part,rig):
    ch={}
    def add(n,pts,parent,group,**k):
        ch[n]=dict(parent=parent,group=group,main=n,follow=[],max_angle_in=None,**k); pa=parent; L=[]
        for i in range(len(pts)-1): L.append(node(f'{n}_{i+1}',pa,pts[i],pts[i+1])); pa=f'{n}_{i+1}'
        ch[n]['nodes']=L
    for k,p in enumerate(skirt_chains(SP)): add(f'sk_{k:02d}',p,'hips','skirt',stiffness=.34,drag=.16,gravity=.55,radius=.011,max_angle=float(np.interp(min(k,NS-k)*360/NS,[0,60,90,150],[178,176,150,90])))
    for k in range(NS):                             # 前面几条跟着同侧大腿抬，正中那条两边各一半；后面的跟着往后伸的腿
        a=((k*360/NS+180)%360)-180; f=float(np.interp(abs(a),[0,30,60,90,120],[.92,.95,.96,.80,.18])); b=float(np.interp(abs(a),[90,120,150,180],[0,.35,.75,.75])); L=[]
        for s,g in(('L',1),('R',-1)):
            m=.5 if abs(a)<1 or abs(a)>179 else float(a*g>0)
            if f*m>0: L.append(dict(bone='thigh'+s,k=round(f*m,3),dir=1))
            if b*m>0: L.append(dict(bone='thigh'+s,k=round(b*m,3),dir=-1))
        ch[f'sk_{k:02d}']['lead']=L
    for s,p in tie_chains(BW).items(): add('tie_'+s,p,'chest','tie',stiffness=.22,drag=.14,gravity=.8,radius=.004,max_angle=48)
    for n,p in zip('RCL',flap_chains(CP,CI)): add('flap_'+n,p,'chest','flap',stiffness=.40,drag=.2,gravity=.6,radius=.004,max_angle=26)
    # 碰撞体：粗细按这具身体的截面量
    J=lambda b,e='head':np.array((rig[b][e][0],-rig[b][e][2],rig[b][e][1]))
    def sec(z,s):
        q=body[(np.abs(body[:,2]-z)<.006)&(body[:,0]*s>.002)&np.isin(part,(2,6,7))]; lo,hi=q.min(0),q.max(0); return np.array(((lo[0]+hi[0])/2,(lo[1]+hi[1])/2,z)),max(hi[0]-lo[0],hi[1]-lo[1])/2
    col=[]
    def cap(n,b,a,e,r): col.append(dict(name=n,bone=b,type='capsule',radius=round(float(r),4),blender=dict(a=bl(a),b=bl(e)),web=dict(a=web(a),b=web(e))))
    def sph(n,b,c,r): col.append(dict(name=n,bone=b,type='sphere',radius=round(float(r),4),blender=dict(center=bl(c)),web=dict(center=web(c))))
    for s,g in(('L',1),('R',-1)):
        c0,r0=sec(.675,g); c1,r1=sec(.60,g); c2,r2=sec(.50,g); h=J('thigh'+s); h=np.array((c0[0],h[1],h[2]-.012)); 
        cap('大腿上'+s,'thigh'+s,h,c0,r0*.99+.004); cap('大腿中'+s,'thigh'+s,c0,c1,r1+.006); cap('大腿下'+s,'thigh'+s,c1,c2,r2+.008)
        hq=body[(np.abs(body[:,2]-.80)<.03)&(body[:,0]*g>0)&(part==2)]; cap('胯'+s,'hips',(g*.045,.012,.80),(g*.045,.0,.90),hq[:,1].max()-.012)
    q=body[(np.abs(body[:,2]-(1.10+fit.DZ))<.01)&(part==2)&(np.abs(body[:,0])<.09)]; f=-q[:,1].min(); bk=q[:,1].max(); z=1.10+fit.DZ
    for g,s in((1,'L'),(-1,'R')): cap('胸'+s,'chest',(g*.030,-f+.060,z+.05),(g*.030,-f+.060,z-.09),.066); cap('背'+s,'chest',(g*.045,bk-.055,z+.09),(g*.045,bk-.055,z-.05),.061)
    for s in 'LR': a,b=J('uarm'+s),J('uarm'+s,'tail'); cap('上臂'+s,'uarm'+s,a,a*.4+b*.6,.040)
    return dict(说明='格式同 hair/bones.json。chains 的 parent：裙 hips，飘带和领后片 chest，各建一个 createHair 实例；tune 按 parent 覆盖 hair.js 顶上的 TUNE，lim_k 是各节分到的摆角，ring 表示首尾相接一圈',骨数=sum(len(c['nodes']) for c in ch.values()),
        tune=dict(hips=dict(bend=100,lim_k=[1,1,1],ring=True,mid=True,hang=.55,droop=.40,deep=.012,couple=.20,rootCouple=.10,soft=.8,inertia=.12,wind=3.0,tipSoft=.25,maxVel=.03),chest=dict(bend=30,lim_k=[.45,.75,1],couple=.0,rootCouple=0,inertia=.2,wind=3.2)),chains=ch,colliders=col)
