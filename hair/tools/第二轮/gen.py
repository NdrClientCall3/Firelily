# 发片表 -> 网格数据
import numpy as np,pickle,sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from shell import Gen; from scipy.interpolate import PchipInterpolator as PC, CubicSpline as CS
import table
g=Gen(); MM=.001
def SHO(p,e):                                      # 中分线处压下去一点，两边成圆肩
    f=np.where(np.abs(e[:,0])>85,1-np.clip((e[:,1]-.05)/.08,0,1),1-np.clip((e[:,1]-.12)/.1,0,1))
    return -4*np.exp(-(p[:,0]/.014)**2)*f
def sp(x,Y,q): return np.stack([PC(x,Y[:,i])(q) for i in range(Y.shape[1])],1)
def WS(ph,s):                                       # 两侧到脸颊高度鼓出去，发尾再收回来
    ph=(ph+180)%360-180; A=np.where(ph<0,6.5,8.)*np.exp(-((np.abs(ph)-98)/26)**2); up=np.clip((s-.35)/.4,0,1); up=up*up*(3-2*up); dn=1-np.clip((s-.80)/.25,0,1)**1.6
    return A*up*dn
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
prof=lambda x:np.maximum(0,1-abs(x)**2.1)**.8         # 截面：中间鼓、两边圆着收下去
def strand(t):
    A=np.array([r[:2] for r in t['rows']],float); B=np.array([r[-2:] for r in t['rows']],float); M=np.array([r[2:4] if len(r)==6 else ((r[0]+r[2])/2,(r[1]+r[3])/2) for r in t['rows']],float)
    m=t['m']; no=t.get('n',5); inner=t.get('inner',0); st=t['step']; s0=A[0,1]; top=s0<.02; isb=st==4
    if t.get('flat'): f=np.array(t['flat'],float); tipA,tipB=f[:2],f[2:]
    else: tipA=tipB=np.array(t['tip'],float)
    A=np.vstack([A,tipA]); B=np.vstack([B,tipB]); M=np.vstack([M,(tipA+tipB)/2])
    P=g.p(M[:,0],M[:,1]); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; L=d[-1]; d/=L
    q=np.linspace(0,1,m+1); q=1-(1-q)**1.4
    C=sp(d,M,q)
    if t.get('flat'): Ea,Eb=sp(d,A,q),sp(d,B,q)
    else:                                             # 宽度按表走到 q0，之后收成一个长而饱满的叶尖
        dA,dB=A-M,B-M; dA[-1]=dA[-2]; dB[-1]=dB[-2]; Da,Db=sp(d,dA,q),sp(d,dB,q); q0=.72 if isb and 0 else t.get('q0',.6)
        if isb: Ea,Eb=sp(d,A,q),sp(d,B,q)
        else:
            r=np.clip((q-q0)/(1-q0),0,1); k=np.maximum(0,1-r**t.get('pw',1.6)); k[-1]=0; Ea=C+Da*k[:,None]; Eb=C+Db*k[:,None]
    we=t.get('we',1); Ea=C+(Ea-C)*we; Eb=C+(Eb-C)*we
    if not top and not isb:                           # 根部窄一点，从上面那片底下钻出来
        k=.45+.55*sm(0,.3,q); Ea=C+(Ea-C)*k[:,None]; Eb=C+(Eb-C)*k[:,None]
    W=np.linalg.norm(g.p(Ea[:,0],Ea[:,1])-g.p(Eb[:,0],Eb[:,1]),axis=1)*1000; W[0]=max(W[0],1.); Wm=W.max()
    if top: W=np.where(q<.12,np.maximum(W,np.interp(.12,q,W)*.8),W)
    vol=t.get('vol',.25); T=np.minimum(W*vol,t.get('cap',12)); T=np.where(W<1e-6,0,T)*(sm(0,.16,q) if top else .5+.5*sm(0,.25,q))
    lift=t['lift']*(sm(.02,.3,q) if top else np.ones_like(q))
    if not top and not isb: lift=lift-(9 if not inner else 8)*(1-sm(0,.33,q))
    if t.get('c3'): lift=t['lift']*sm(0,.12,q)
    cur=t.get('fl',0)*np.clip((q-.6)/.4,0,1)**1.8+WS(C[:,0],C[:,1])*(.4 if inner else 1)*(0 if isb else 1)+t.get('arc',0)*np.sin(np.pi*np.clip(q,0,1)**1.6)**1.4
    pk=lift+cur; u=np.linspace(-1,1,no); la,lb=t.get('la',0),t.get('lb',0)
    def tilt(x):
        o=(la*max(0,-x)+lb*max(0,x))*np.clip(W/Wm,0,1)**.7*(1 if not t.get('lbr') else .12+.88*sm(.44,.73,q))
        if t.get('c3'): o=o+max(0,x)**1.5*((5.2-(pk-T))*(1-sm(.40,.60,q)))        # 靠头带那条边压在头带上面
        if t.get('c3'): o=o-5*max(0,-x)*(1-sm(.2,.5,q))
        return o
    at=lambda x: C+(Ea-C)*max(0,-x)+(Eb-C)*max(0,x)
    def dip(p,e):
        f=np.where(np.abs(e[:,0])>85,1-np.clip((e[:,1]-.05)/.08,0,1),1-np.clip((e[:,1]-.12)/.1,0,1)); return -4*np.exp(-(p[:,0]/.014)**2)*f
    def pt(e,h,x):
        p=g.p(e[:,0],e[:,1]); n=g.n(e[:,0],e[:,1]); return p+n*((h+(dip(p,e) if st in(5,6) else 0))*MM)[:,None]
    if t.get('c3'):
        nr=len(A)-1; PP=[];NN=[]
        for x in u:
            e=np.stack([M[i]+(A[i]-M[i])*max(0,-x)+(B[i]-M[i])*max(0,x) for i in range(nr)]); PP.append(g.p(e[:,0],e[:,1])); NN.append(g.n(e[:,0],e[:,1]))
        PP,NN=np.array(PP),np.array(NN); dk=d[:nr]; NN[:,0]=NN[:,0]*.3+np.array([0,-.1,.9])
        ys=np.linspace(-.036,-.0721,12); z0,z1=g.p(np.array([95.]),np.array([0.]))[0,2],g.p(np.array([0.]),np.array([0.]))[0,2]
        ln=np.vstack([np.stack([ys*0,ys,np.interp(-ys,[.0,.08],[z0,z1])],1),g.p(np.zeros(20),np.linspace(.004,B[0,1],20))]); dl=np.r_[0,np.cumsum(np.linalg.norm(np.diff(ln,axis=0),axis=1))]
        for j,x in enumerate(u): PP[j,0]=[np.interp((x+1)/2*dl[-1],dl,ln[:,c]) for c in range(3)]
        def pt(e,h,x):
            j=int(np.argmin(np.abs(u-x))); p=g.p(e[:,0],e[:,1]); n=g.n(e[:,0],e[:,1]); f=np.clip((q-d[2])/(d[3]-d[2]),0,1)[:,None]; f=f*f*(3-2*f)
            p2=CS(dk[:5],PP[j][:5])(np.minimum(q,dk[4])); n2=CS(dk[:5],NN[j][:5])(np.minimum(q,dk[4])); p=p2*(1-f)+p*f; n=n2*(1-f)+n*f; n/=np.linalg.norm(n,axis=1,keepdims=True); p[0,0]=.003*(1 if A[1,0]<0 else -1); n[0,0]=0
            return p+n*((h-4*(1-.8*max(0,x))*np.exp(-(p[:,0]/.014)**2))*MM)[:,None]
    xi=[u[-2],0,u[1]] if no>=5 else [0]
    ring=[pt(at(x),pk-T+T*prof(x)+tilt(x),x) for x in u]+[pt(at(x),pk-T-np.minimum(W*.07,3)*(1-x*x)-.8*(W>1e-6)+tilt(x),x) for x in xi]
    V=np.stack(ring,1); K=V.shape[1]; tip=not t.get('flat'); V=V.reshape(-1,3); F=[]
    if tip: V=np.vstack([V[:m*K],V[m*K:].mean(0)[None]])
    for i in range(m):
        for j in range(K):
            a,b=i*K+j,i*K+(j+1)%K; F.append((a,b,m*K) if tip and i==m-1 else (a,b,b+K,a+K))
    def capf(o):
        out=list(range(no)); inn=[no-1]+list(range(no,K))+[0]; T_=[]; i=j=0
        while i<no-1 or j<len(inn)-1:
            if j>=len(inn)-1 or (i<no-1 and i/(no-1)<=j/(len(inn)-1)): T_.append((out[i],out[i+1],inn[::-1][j])); i+=1
            else: T_.append((out[i],inn[::-1][j+1],inn[::-1][j])); j+=1
        return [tuple(o+x for x in f) for f in T_ if len(set(f))==3]
    if not top: F+=[f[::-1] for f in capf(0)]
    if not tip: F+=capf(m*K)
    fm=np.array(F[(m//2)*K+no//2]); nn=np.cross(V[fm[1]]-V[fm[0]],V[fm[2]]-V[fm[0]]); on=g.n(np.array([C[m//2,0]]),np.array([C[m//2,1]]))[0]
    if nn@on<0: F=[f[::-1] for f in F]
    n=len(V); uv=np.zeros((n,2)); lay=np.zeros(n); us=list((u+1)/2)+[(x+1)/2 for x in xi]
    # 暗色块：靠沟一侧的长楔形，越往下越宽，到尖上占一半；存成带符号的距离，0 处是边界
    sd=t.get('sd',0); vv=q; wd=np.where(vv<.86,.44*sm(.34,.86,vv),.44+.10*sm(.86,1.,vv)); shd=np.ones(n); hl=np.zeros(n)
    for i in range(m+1):
        for j in range(K):
            k=i*K+j
            if k>=n: continue
            uv[k]=(us[j],q[i]); lay[k]=1 if j>=no else 0; ed=us[j] if sd<0 else 1-us[j]; shd[k]=(ed-wd[i])/.5+.0 if sd else 1; hl[k]=t.get('hl',0)*np.clip(1-abs(us[j]-.5)/.5,0,1)
    if tip: uv[-1]=(.5,1); shd[-1]=0 if sd else 1
    shd=np.clip(shd,-1,1); ow=np.interp(uv[:,1],[0,.7,.93,1],[1,1,.6,0]) if tip else np.interp(uv[:,1],[0,.9,1],[1,1,.8])
    sv=np.repeat(C[:,1],K)[:n].copy(); sv[-1]=C[-1,1]
    return dict(name=t['name'],V=V,F=F,uv=uv,under=lay,shd=shd,sd=sd,hl=hl,CS=C[:,1],CP=g.p(C[:,0],C[:,1])+g.n(C[:,0],C[:,1])*((pk-T*.5)*MM)[:,None],ow=ow*(.6 if st==7 else .8 if inner else 1),inner=t.get('ia',inner),grp=t['grp'],step=st,s=sv,K=K,m=m,no=no,W=Wm*MM)
def band():
    ph=np.linspace(-72,72,41); top=PC([0,30,45,60,72],[.137,.147,.168,.205,.245]); bot=PC([0,30,45,60,72],[.238,.26,.293,.342,.39])
    w=np.array([0,.06,.35,.65,.94,1.]); hh=np.array([.0,2.6,3.4,3.4,2.6,.0]); V=[];uv=[]
    for i,p in enumerate(ph):
        s=top(abs(p))+(bot(abs(p))-top(abs(p)))*w; e=np.full(6,p); P=g.p(e,s); N=g.n(e,s); n=N.mean(0); n/=np.linalg.norm(n)
        # 截面拉直：带子横向是平的，不跟着头发鼓
        a,b=P[0],P[-1]; Q=a+(b-a)*w[:,None]; bow=((P-Q)@n)[:,None]*n*.75
        sink=-9*np.clip((abs(p)-63)/11,0,1)**1.3
        Q=Q+bow+n*((BL+hh+sink-np.array([1.8,1.4,.6,0,0,0]))*MM)[:,None]; V+=list(Q); V.append(Q[4]-n*.0045); V.append(Q[1]-n*.0045); uv+=[(x,i/40) for x in w]+[(.9,i/40),(.1,i/40)]
    K=8;F=[(i*K+j,i*K+(j+1)%K,(i+1)*K+(j+1)%K,(i+1)*K+j) for i in range(40) for j in range(K)]; V=np.array(V)
    F+=[(0,7,1),(1,7,6),(1,6,4),(1,4,3),(1,3,2),(4,6,5)]; b=40*K; F+=[tuple(b+x for x in f[::-1]) for f in F[-6:]]
    nn=np.cross(V[F[8*20+2][1]]-V[F[8*20+2][0]],V[F[8*20+2][2]]-V[F[8*20+2][0]])
    if nn[1]>0: F=[f[::-1] for f in F]
    n=len(V); return dict(name='头带',V=V,F=F,uv=np.array(uv),under=np.zeros(n),ow=np.ones(n),inner=0,grp='head',step=8,s=np.zeros(n),K=K,m=40,col=(.95,.95,.95))
BL=1.6
def cap():
    ph=np.linspace(-180,180,37)[:-1]; end=PC([0,60,75,88,100,115,140,180],[.27,.33,.42,.46,.68,.80,.86,.88]); r=np.linspace(.01,1,12); V=[];uv=[]
    for p in ph:
        s=end(abs(p))*r; V+=list(g.p(np.full(12,p),s)); uv+=[(p/360+.5,x) for x in r]
    F=[(i*12+j,((i+1)%36)*12+j,((i+1)%36)*12+j+1,i*12+j+1) for i in range(36) for j in range(11)]; V=np.array(V); f=F[5]; nn=np.cross(V[f[1]]-V[f[0]],V[f[2]]-V[f[0]])
    if nn@(V[f[0]]-np.array([0,0,1.45]))<0: F=[f[::-1] for f in F]
    n=len(V); return dict(name='衬底',V=V,F=F,uv=np.array(uv),under=np.zeros(n),ow=np.zeros(n),inner=1,grp='head',step=6,s=np.zeros(n),K=12,m=36,cap=1,col=(.12,.12,.12))
def chains(S):
    """每束一条骨链；节点取主束中线上的点，前三成跟 head"""
    D={x['name']:x for x in S}; own={}; out={}
    for c,(n,main,fol,st,dr,gv,ra) in table.CH.items():
        if main not in D: continue
        x=D[main]; sv=x['CS']; a,b=sv[0],sv[-1]; fx=a+.30*(b-a); no=np.linspace(fx,b,n+1); pts=np.stack([np.interp(no,sv,x['CP'][:,k]) for k in range(3)],1)
        out[c]=dict(s=no,p=pts,par=dict(stiffness=st,drag=dr,gravity=gv,radius=ra),n=n,main=main,fol=fol)
        own[main]=(c,1.); own.update({f:(c,.5 if f[:2] in('内_','鬓垫','颈侧') else 1.) for f in fol})
    return out,own
def weights(x,CHN,own):
    n=len(x['V']); v=x['s']
    if x['name'] not in own: return {'head':np.ones(n)}
    c,amp=own[x['name']]; h=CHN[c]; N=h['s']; k=h['n']; seg=N[1]-N[0]; w=[]
    r=sm(N[0]-.02,N[0]+.6*seg,v)                      # 离开 head 的过渡
    for j in range(k):
        up=np.ones(n) if j==0 else sm(N[j]-.4*seg,N[j]+.4*seg,v); dn=np.zeros(n) if j==k-1 else sm(N[j+1]-.4*seg,N[j+1]+.4*seg,v); w.append(up-dn if j<k-1 else up)
    W={'%s_%d'%(c,j+1):amp*r*np.clip(w[j],0,1) for j in range(k)}; W['head']=1-sum(W.values()); return W
def bones(CHN):
    import json; R=lambda p:[round(float(z),4) for z in p]; web=lambda p:[round(float(p[0]),4),round(float(p[2]),4),round(float(-p[1]),4)]
    for h in CHN.values():                            # 碰撞半径不超过静止时离头的距离，免得一开始就被顶开
        dm=min(min(np.linalg.norm(p-np.array(c))-r for c,r in (((0,-.020,1.468),.117),((0,-.055,1.385),.095))) for p in h['p'][1:]); h['par']['radius']=round(float(max(.003,min(h['par']['radius'],dm-.001))),4); h['dm']=dm
    print('静止离头最近(mm)',{c:round(h['dm']*1000,1) for c,h in CHN.items() if h['dm']<.008})
    o={}
    for c,h in CHN.items():
        o[c]=dict(parent='head',main=h['main'],follow=h['fol'],**h['par'],nodes=[dict(name='%s_%d'%(c,j+1),parent='head' if j==0 else '%s_%d'%(c,j),blender=dict(head=R(h['p'][j]),tail=R(h['p'][j+1])),web=dict(head=web(h['p'][j]),tail=web(h['p'][j+1]))) for j in range(h['n'])])
    B=lambda n,b,r,a,e=None: dict(name=n,bone=b,type='capsule' if e else 'sphere',radius=r,blender=dict(a=a,b=e) if e else dict(center=a),web=dict(a=web(a),b=web(e)) if e else dict(center=web(a)))
    col=[B('颅','head',.117,[0,-.020,1.468]),B('脸颊','head',.095,[0,-.055,1.385]),B('颈','neck',.043,[0,-.005,1.30],[0,.008,1.215]),B('左肩','chest',.042,[.050,.012,1.196],[.108,.012,1.178]),B('右肩','chest',.042,[-.050,.012,1.196],[-.108,.012,1.178])]
    json.dump(dict(说明='blender 为 Blender 世界坐标（Z 上，脸朝 -Y，米），web 为网页坐标 (x,z,-y)。stiffness 每步拉回静止姿势的比例，drag 速度衰减，gravity 相对重力，radius 碰撞半径（米）。都是起步值，肩和颈按规范的身体尺寸估计，身体做好后再对',骨数=sum(len(v['nodes']) for v in o.values()),chains=o,colliders=col),open('bones.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
def allstr(upto=9): return [strand(t) for t in table.T if t['step']<=upto]+([cap()] if upto>=6 else [])+([band()] if upto>=8 else [])
def capshell():
    ph=np.linspace(-180,180,49)[:-1]; t=np.linspace(.004,1,17); V=[];uv=[]
    for p in ph:
        e=(.6 if abs(p)<62 else 1.); V+=list(g.p(np.full(17,p),t*e)); uv+=[(p/360+.5,x) for x in t]
    F=[(i*17+j,i*17+j+1,((i+1)%48)*17+j+1,((i+1)%48)*17+j) for i in range(48) for j in range(16)]; n=len(V); V=np.array(V); f=F[5]; nn=np.cross(V[f[1]]-V[f[0]],V[f[2]]-V[f[0]])
    if nn@(V[f[0]]-np.array([0,0,1.45]))<0: F=[f[::-1] for f in F]
    return [dict(name='发帽',V=V,F=F,uv=np.array(uv),under=np.zeros(n),ow=np.ones(n),inner=0,grp='head',step=2,s=np.zeros(n),K=17,m=48,col=(.8,.6,.3))]
def flat():                                          # 分区：只留从中分线下来的大片，贴在壳面上不分前后、不加厚
    o=[]
    for t in table.T:
        if t['step'] in(4,5,6) and not t.get('inner') and '尖' not in t['name'] and '耳' not in t['name']: o.append(strand(dict(t,lift=0,vol=.02,fl=0,arc=0)))
    return o
if __name__=='__main__':
    a=sys.argv[1] if len(sys.argv)>1 else '9'; S=capshell() if a=='2' else flat() if a=='3' else allstr(int(a)); tri=sum(sum(len(f)-2 for f in s['F']) for s in S); 
    CHN,own=chains(S)
    for x in S:
        x['wt']=weights(x,CHN,own)
        if x['name'] in table.COL: x['col']=table.COL[x['name']]
    if a=='9': bones(CHN); print(len(CHN),'条链',sum(h['n'] for h in CHN.values()),'根骨')
    print(len(S),'片',tri,'三角面'); pickle.dump(S,open('tmp/strands.pkl','wb'))
