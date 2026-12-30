# 趾甲：在细分后的趾尖上取一块，按甲的弧度铺一片圆角甲面，两侧和甲根埋进肉里，前缘露一点边
import numpy as np,rou
# 半宽 长 前缘离趾尖(沿甲面往后) mm
JIA=[(6.8,13.6,2.7),(4.5,7.4,.2),(4.2,6.8,.2),(3.8,6.0,.2),(3.2,4.8,.3)]   # 第三个数：前缘离趾尖的水平距离; TILT=[-2,1,6,13,24]; YAW=[-7,-3,0,2,4]
TILT=[-2,1,6,13,24]; YAW=[-7,-3,0,2,4]
def nails(foot,off=0.0,n=4):
    out=[]
    for i,(t,(hw,ln,back)) in enumerate(zip(rou.TOE.values(),JIA)):
        mask=np.zeros((1,5),bool); mask[:,i]=True; f=lambda X:foot.part(X,np.repeat(mask,len(X),0)); gr=lambda X,e=.3:np.stack([f(X+np.eye(3)[k]*e)-f(X-np.eye(3)[k]*e) for k in range(3)],1)
        c=np.array(t['c'],float); g=c[-1]-c[-2]; g=np.r_[g/np.hypot(*g),0]; lat=np.array([-g[1],g[0],0]); lat*=np.sign(lat[1])
        ro=np.radians(t['roll']+TILT[i]); up=np.array([0,0,1.])*np.cos(ro)+lat*np.sin(ro)
        # 沿趾背中线往前走，找趾尖处法线抬到 ~20 度的点当前缘
        zc=4.5 if i else 9
        def hit(P,d):
            a=np.zeros(len(P)); b=np.full(len(P),16.)
            for _ in range(26): m=(a+b)/2; v=f(P+d*m[:,None])<0; a=np.where(v,m,a); b=np.where(v,b,m)
            return P+d*a[:,None]
        A=np.r_[c[-1],zc]-g*(8 if i else 13); th=np.radians(np.linspace(110,-25 if i else 5,90)); D=np.cos(th)[:,None]*g+np.sin(th)[:,None]*up; Q=hit(np.repeat(A[None],90,0),D)
        N=gr(Q); N/=np.linalg.norm(N,axis=1,keepdims=True); up_ang=np.degrees(np.arcsin(np.clip(N@up,-1,1))); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]
        tu=(Q@g).max(); dt=np.interp(-back,(Q@g)-tu,d); dt=dt if i==0 else np.interp(-27,-np.minimum.accumulate(up_ang),d); dm=dt-ln/2
        C=np.array([np.interp(dm,d,Q[:,k]) for k in range(3)]); nn=gr(C[None])[0]; nn/=np.linalg.norm(nn); fw=g-nn*(g@nn); fw/=np.linalg.norm(fw); b=np.cross(nn,fw); b*=np.sign(b@lat); yw=np.radians(YAW[i]); fw,b=fw*np.cos(yw)+b*np.sin(yw),b*np.cos(yw)-fw*np.sin(yw)
        # 皮肤在甲片范围里的高度，拟合成一片简单弧面
        x,y=[v.ravel() for v in np.meshgrid(np.linspace(-1,1,9)*hw,np.linspace(-1,.55,9)*ln/2)]; S=hit(C-nn*6+b*x[:,None]+fw*y[:,None],np.repeat(nn[None],81,0)); h=(S-C)@nn
        a,v=np.meshgrid(np.linspace(-1,1,n+1),np.linspace(-1,1,n+1)); X=a*np.sqrt(1-np.where(v<0,.50,.22)*v*v*.5)*hw; Y=v*np.sqrt(1-np.where(v<0,.62 if i==0 else .95,.66 if i==0 else .62)*a*a*.5)*ln/2
        r=a.ravel(); q=v.ravel(); top=lambda X,Y:(hit(C-nn*6+b*X.ravel()[:,None]+fw*Y.ravel()[:,None],np.repeat(nn[None],X.size,0))-C)@nn
        hs=top(X,Y); e=.6; y0=np.minimum(Y,ln*.18); h0=top(X,y0); sl=(h0-top(X,y0-e))/e; fr=h0+(Y-y0).ravel()*np.maximum(sl,-.42)-.016*(Y-y0).ravel()**2        # 前缘不跟着趾尖掉下去
        H=np.maximum(hs,fr)+(.38+0*r if i==0 else .26+.22*r*r*(q<.8))-np.where(q<0,.20,0.)*q*q+off
        G=(C+b*X.ravel()[:,None]+fw*Y.ravel()[:,None]+nn*H[:,None]).reshape(n+1,n+1,3)
        # 四周折边
        per=[(0,j) for j in range(n+1)]+[(j,n) for j in range(1,n+1)]+[(n,j) for j in range(n-1,-1,-1)]+[(j,0) for j in range(n-1,0,-1)]; cen=G.reshape(-1,3).mean(0); V=list(G.reshape(-1,3)); F=[]
        id=lambda r,c:r*(n+1)+c
        for r in range(n):
            for q_ in range(n): F.append([id(r,q_),id(r,q_+1),id(r+1,q_+1),id(r+1,q_)])
        s0=len(V)
        for r,q_ in per: d_=G[r,q_]-cen; d_-=nn*(d_@nn); d_/=np.linalg.norm(d_); V.append(G[r,q_]+d_*(.10)-nn*(.9 if r<n else .55))
        m=len(per)
        for j in range(m): a_,b_=per[j],per[(j+1)%m]; F.append([id(*a_),s0+j,s0+(j+1)%m,id(*b_)])
        V=np.array(V); F=np.array(F); p=V[F[0]]; 
        if np.cross(p[1]-p[0],p[2]-p[0])@nn<0: F=F[:,::-1]
        out.append((V,F,dict(C=C,n=nn,fw=fw,b=b,hw=hw,ln=ln)))
    return out
