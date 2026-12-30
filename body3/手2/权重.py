# 按骨架给每个控制点配权重，按关节转（线性混合），出各手势的网格
import numpy as np, json, sys
import 塑形, 解剖 as A
from 塑形 import Hand
from scipy.spatial.transform import Rotation as Ro
NAME={'食':'ix','中':'md','无':'rg','小':'pk','拇':'th'}
def ss(t): t=np.clip(t,0,1); return t*t*(3-2*t)
class Rig:
    def __init__(s,net='tmp/net.npz'):
        s.H=Hand(); d=np.load(net); j=json.load(open(net.replace('.npz','.json'))); s.X=d['X']; s.F=d['F']; s.mat=d['mat']; s.ns=int(d['ns']); s.tag=j['tag']; s.nail=j['nail']; s.R=s.H.R
        s.bones=['hand']+[NAME[k]+str(i) for k in '食中无小拇' for i in(1,2,3)]; B={b:i for i,b in enumerate(s.bones)}; n=len(s.X); W=np.zeros((n,len(s.bones))); s.B=B
        loc={k:s.H.f[k].loc(s.X) for k in '食中无小拇'}; own={}
        for k,(I,Sk) in s.nail.items():
            for i in sum(I,[])+Sk: own[i]=k
        # 四指：各自沿指长算"过了掌指关节多少"，横向按离哪根近分
        prox=np.zeros((n,4)); lat=np.zeros((n,4))
        for c,k in enumerate('食中无小'):
            g=s.H.f[k]; sj,q=loc[k]; u=sj+q[:,0]-g.b; palm=q[:,2]<0; prox[:,c]=ss((u+np.where(palm,2,7.))/np.where(palm,15,14.)); lat[:,c]=np.exp(-((q[:,1]/(塑形.W[k][0]*1.0))**2)*1.2)
        lat/=lat.sum(1,keepdims=True)+1e-12
        for i in range(n):
            t=s.tag[i] if i<len(s.tag) else own.get(i,'')
            if i in own: W[i,B[NAME[own[i]]+'3']]=1; continue
            if t in '食中无小拇' and t!='':
                k=t; g=s.H.f[k]; sj,q=loc[k]; u=sj[i]+q[i,0]; b,c=NAME[k],g.c; hb=4.6 if k!='小' else 4.0
                if k=='拇': x1=ss((u-c[1]+6)/12); x2=ss((u-c[2]+5)/10); 
                else: x1=ss((u-c[1]+hb)/(2*hb)); x2=ss((u-c[2]+hb*.9)/(1.8*hb))
                if k=='拇': W[i,B['th1']]=1-x1; W[i,B['th2']]=x1*(1-x2); W[i,B['th3']]=x1*x2
                else:
                    m=prox[i,'食中无小'.index(k)]; W[i,0]=1-m; W[i,B[b+'1']]=m*(1-x1); W[i,B[b+'2']]=m*x1*(1-x2); W[i,B[b+'3']]=m*x1*x2
                continue
            if t=='腕': W[i,0]=1; continue
            for c,k in enumerate('食中无小'): W[i,B[NAME[k]+'1']]=prox[i,c]*lat[i,c]
            sj,q=loc['拇']; g=s.H.f['拇']; r=np.hypot(q[i,1],q[i,2]); a=ss((sj[i]+q[i,0]+2)/(g.c[1]*.75))*ss((24-r)/15)*(1-ss((q[i,1]*0+r-17)/12)); a*=1-W[i,1:].sum(); W[i,B['th1']]=a; W[i,0]=1-W[i,1:].sum()
        # 揉匀（掌和鱼际）
        import cc; E=np.array(list(cc.edges_of([list(map(int,f)) for f in s.F]))); val=np.zeros(n); np.add.at(val,E[:,0],1); np.add.at(val,E[:,1],1); pm=np.array([1. if i<len(s.tag) and s.tag[i] in('掌','鱼际') else (.5 if i<len(s.tag) and s.tag[i]=='根' else 0) for i in range(n)])
        for _ in range(4): c=np.zeros_like(W); np.add.at(c,E[:,0],W[E[:,1]]); np.add.at(c,E[:,1],W[E[:,0]]); W+=(c/val[:,None]-W)*(pm*.5)[:,None]
        g=s.H.f['拇']; md=g.C[int(g.c[1]*.7/.4)]; nr=np.clip(1.25-np.linalg.norm(s.X-md,axis=1)/36,0,1)*(pm>0)
        for _ in range(12): c=np.zeros_like(W); np.add.at(c,E[:,0],W[E[:,1]]); np.add.at(c,E[:,1],W[E[:,0]]); W+=(c/val[:,None]-W)*(nr*.55)[:,None]
        W[W<.004]=0; W[W<np.sort(W,1)[:,-4:-3]]=0; s.W=W/W.sum(1,keepdims=True)
    def mats(s,flex=None,spr=None,thumb=None,roll=None):
        """flex 每指三关节屈曲；spr 张合；thumb=(yaw,pit,twist,f1,f2)：掌骨方向、绕自身转、两节屈曲。返回每根骨的 (R,t)"""
        Rr=s.R; P=A.rays(flex or A.FLEX,spr or A.SPR,None,roll); M=[(np.eye(3),np.zeros(3))]
        J,Fr=Rr['拇']; 
        if thumb is not None:
            y,p,tw,f1,f2=thumb; y,p=np.radians(y),np.radians(p); t=np.array([np.cos(y)*np.cos(p),np.sin(y)*np.cos(p),-np.sin(p)]); t0=Fr[0][:,0]; ax=np.cross(t0,t); an=np.degrees(np.arctan2(np.linalg.norm(ax),t0@t)); F=(A.rot(ax,an) if an>1e-6 else np.eye(3))@Fr[0]; F=A.rot(t,tw)@F
            JJ=[J[0],J[0]+t*np.linalg.norm(J[1]-J[0])]; FF=[F]
            for a,L in zip((f1,f2),np.linalg.norm(np.diff(J,axis=0),axis=1)[1:]): F=F@A.rot([0,1,0],a); FF.append(F); JJ.append(JJ[-1]+F[:,0]*L)
            P['拇']=(np.array(JJ),FF)
        for k in '食中无小拇':
            J0,F0=Rr[k]; J1,F1=P[k]; o=0 if k=='拇' else 1
            for i in range(3): Q=F1[i+o]@F0[i+o].T; M.append((Q,J1[i+o]-Q@J0[i+o]))
        s.P=P; return M
    def skin(s,M,X=None):
        X=s.X if X is None else X; Y=np.zeros_like(X)
        for i,(Q,t) in enumerate(M): Y+=s.W[:,i:i+1]*(X@Q.T+t)
        return Y
POSE={
 '握拳':dict(flex={'食':(76,98,55),'中':(82,100,58),'无':(84,100,58),'小':(84,96,58)},spr={'食':0,'中':0,'无':0,'小':1},thumb=(-22,52,-28,42,48)),
 '张开':dict(flex={'食':(-6,3,2),'中':(-4,3,2),'无':(-4,4,2),'小':(-6,5,3)},spr={'食':-13,'中':-2,'无':9,'小':22},thumb=(-52,14,4,2,2)),
 '扶边':dict(flex={'食':(56,30,14),'中':(58,34,14),'无':(58,36,14),'小':(54,34,14)},spr={'食':-5,'中':-1,'无':3,'小':8},thumb=(-24,50,-24,10,14),roll={'食':-7,'中':-1,'无':3,'小':8}),
}
def pt(r,M,k,bone,s_,side,h=.96):
    """指上弧长 s_ 处的皮肤点和朝外方向；side='掌'/'背'"""
    g=r.H.f[k]; i=int(np.clip(s_,0,g.L-.5)/.4); hh=g.hp if side=='掌' else g.hd; sg=-1 if side=='掌' else 1; p=g.C[i]+sg*g.F[i][:,2]*hh(g.S[i])*h; Q,t=M[r.B[NAME[k]+bone]]; return Q@p+t,sg*(Q@g.F[i][:,2])
def pinch(r):
    from scipy.optimize import least_squares
    base={'中':(34,38,17),'无':(29,35,15),'小':(23,31,15)}; sp={'食':-1,'中':0,'无':4,'小':12}; b0=np.array([46,58,26,-16,40,-40,6,6.]); w=np.array([.05,.04,.08,.05,.06,.035,.06,.05]); g,h=r.H.f['食'],r.H.f['拇']
    ax=lambda M,k,f_:(lambda i,Q,t:f_.C[i]@Q.T+t)(np.nonzero(f_.S>f_.c[2])[0][::4],*M[r.B[NAME[k]+'3']])
    def f(x,full=False):
        M=r.mats({'食':tuple(x[:3]),**base},sp,tuple(x[3:])); a,na=pt(r,M,'食','3',g.L-3.0,'掌'); b,nb=pt(r,M,'拇','3',h.L-3.5,'掌'); A1,A2=ax(M,'食',g),ax(M,'拇',h); dm=np.linalg.norm(A1[:,None]-A2[None],axis=2).min()
        return (M,a,b,na,nb,dm) if full else np.r_[(a-b)*1.2,(na+nb)*7,max(0,11.3-dm)*6,(x-b0)*w]
    x=least_squares(f,b0,bounds=([34,20,5,-55,5,-62,-10,-12],[85,74,34,15,75,30,50,60])).x; M,a,b,na,nb,dm=f(x,True); print('捏：指肚相距',np.linalg.norm(a-b).round(2),'mm，两指肚夹角',np.degrees(np.arccos(np.clip(-na@nb,-1,1))).round(0),'骨芯距',dm.round(1),'参数',x.round(0)); return M
def fist(r):
    from scipy.optimize import least_squares, brentq
    fl={}; bd={'食':(80,64),'中':(84,64),'无':(85,64),'小':(84,62)}; sp={'食':0,'中':0,'无':1,'小':2}; rl={'食':-5,'中':-1,'无':1,'小':3}
    for k,(m,d) in bd.items():                                     # 近指间关节弯到指尖刚碰掌心
        I=[i for i in range(len(r.tag)) if r.tag[i]==k and r.W[i,r.B[NAME[k]+'3']]>.95]
        def gap(p): M=r.mats({**A.FLEX,k:(m,p,d)},sp,None,rl); return r.H.palm(r.skin(M)[I]).min()+.3
        P=np.arange(80,118,2.); G=[gap(p) for p in P]; j=next((i for i,q in enumerate(G) if q<0),len(P)-1); fl[k]=(m,float(np.clip(P[max(j-1,0)],{'食':108,'中':106,'无':100,'小':94}[k],114)),d)
    b0=np.array([-20,46,26,42,42.]); w=np.array([.10,.10,.08,.08,.08]); h=r.H.f['拇']; gm=r.H.f['中']; gi=r.H.f['食']
    def f(x,full=False):
        M=r.mats(fl,sp,tuple(x),rl); a,na=pt(r,M,'中','2',(gm.c[1]+gm.c[2])/2,'背'); b,nb=pt(r,M,'拇','3',h.L-3,'掌'); c,nc=pt(r,M,'食','2',(gi.c[1]+gi.c[2])/2,'背'); e,_=pt(r,M,'拇','2',h.c[2]-6,'掌'); a=a+na*2.0
        return (M,a,b) if full else np.r_[(a-b)*1.0,max(0,4.5-(e-c)@nc)*2,(na+nb)*4,(x-b0)*w]
    x=least_squares(f,b0,bounds=([-34,30,-10,20,15],[-6,60,50,62,66])).x; M,a,b=f(x,True); print('握拳：四指',{k:tuple(int(q) for q in v) for k,v in fl.items()},'拇指肚离中指',np.linalg.norm(a-b).round(1),x.round(0)); return M
def sub2(X,F):
    import cc; Y,G=cc.subdiv([list(map(int,f)) for f in F],X); Y,G=cc.subdiv(G,Y); return Y,np.array(G)
def depth(r,Y,G):
    """不同手指之间、手指和掌之间真扎进去多深"""
    from scipy.spatial import cKDTree
    N=np.zeros_like(Y); fn=np.cross(Y[G[:,2]]-Y[G[:,0]],Y[G[:,3]]-Y[G[:,1]]); [np.add.at(N,G[:,i],fn) for i in range(4)]; N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9
    Wm,_=sub2(r.W,r.F); g=np.where(r.B['hand']==Wm.argmax(1),0,1+(Wm.argmax(1)-1)//3); st=np.zeros(len(Y),bool); st[np.unique(G[np.repeat(r.mat,16)==0])]=True; out={}
    for a in range(1,6):
        A_=np.nonzero((g==a)&st&(Wm[:,0]<.02))[0]
        for b in range(0,6):
            if a==b: continue
            B_=np.nonzero((g==b)&st)[0]; d,i=cKDTree(Y[B_]).query(Y[A_]); q=((Y[A_]-Y[B_][i])*N[B_][i]).sum(1); m=(d<5)&(q<0)&(np.abs(q)>.8*d); dd=float((-q[m]).max()) if m.any() else 0
            if dd>.35: out['掌食中无小拇'[a]+'→'+'掌食中无小拇'[b]]=round(dd,2)
    return out
if __name__=='__main__':
    sys.path.insert(0,'G:/Firelily_game/model3d/body3/tools'); r=Rig(); m2=np.repeat(r.mat,16); np.savez('tmp/w.npz',W=r.W,bones=r.bones)
    for n in ('握拳','捏','张开','扶边'):
        M=pinch(r) if n=='捏' else fist(r) if n=='握拳' else r.mats(**POSE[n]); Y,G=sub2(r.skin(M),r.F); print(n,'互扎 毫米',depth(r,Y,G)); ex={}
        if n=='扶边':
            x0,x1,y0,y1,z0,z1=73,79,-62,48,-78,-30; q=np.array([[x,y,z] for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)],float); q[:,0]-=.23*q[:,1]+1; f_=np.array([[0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]]); d_=r.H; ex=dict(bP=q,bF=f_)
        np.savez(f'tmp/pose_{n}.npz',P=Y,F=G,m=m2,**ex)
else: sys.path.insert(0,'G:/Firelily_game/model3d/body3/tools')
