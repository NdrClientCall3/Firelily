# 发片表 -> 网格数据
import numpy as np,pickle,sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from shell import Gen; from scipy.interpolate import PchipInterpolator as PC, CubicSpline as CS
import table
g=Gen(); MM=.001
def SHO(p,e):                                      # 中分线处压下去一点，两边成圆肩
    f=np.where(np.abs(e[:,0])>85,1-np.clip((e[:,1]-.05)/.08,0,1),1-np.clip((e[:,1]-.12)/.1,0,1))
    return -4*np.exp(-(p[:,0]/.014)**2)*f
def sp(x,Y,q): return np.stack([PC(x,Y[:,i])(q) for i in range(Y.shape[1])],1)
def WS(ph,s):                                       # 两侧到脸颊高度再鼓出去一点（原图 01、05），左边更飘
    ph=(ph+180)%360-180; A=np.where(ph<0,6.,8.5)*np.exp(-((np.abs(ph)-95)/24)**2); return A*np.clip((s-.38)/.42,0,1)**1.5+15*np.exp(-((ph-124)/17)**2)*np.clip((s-.42)/.5,0,1)**1.4
def strand(t):
    m=int(round(t['m']*(1.75 if t['m']==16 else 1.95 if t['m']>16 else 1.3))) if t['step']!=7 else t['m']; no=t.get('n',5); inner=t.get('inner',0)
    A=np.array([r[:2] for r in t['rows']],float); B=np.array([r[-2:] for r in t['rows']],float); M=np.array([r[2:4] if len(r)==6 else ((r[0]+r[2])/2,(r[1]+r[3])/2) for r in t['rows']],float); R=A
    if t.get('flat'): f=np.array(t['flat'],float); tipA,tipB=f[:2],f[2:]
    else: tipA=tipB=np.array(t['tip'],float)
    A=np.vstack([A,tipA]); B=np.vstack([B,tipB]); M=np.vstack([M,(tipA+tipB)/2]); mid=M
    # 参数按中线在壳面上的长度
    P=g.p(mid[:,0],mid[:,1]); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; L=d[-1]; d/=L
    q=np.linspace(0,1,m+1); q=q-.10*np.sin(2*np.pi*q)/(2*np.pi)*0+0; q=1-(1-q)**1.12; q=1-(1-q)**1.35 if t['step']>4 else q
    Ea,Eb=sp(d,A,q),sp(d,B,q); C=sp(d,M,q)
    if not t.get('flat') and t['step']!=4 and t['step']!=7:                        # 尾端：从六成处开始慢慢收成细长的尖
        q0=t.get('q0',.72 if t.get('m')>=16 else .6); r=np.clip((q-q0)/(1-q0),0,1); w0=np.linalg.norm(Ea-Eb,axis=1); i0=np.argmin(np.abs(q-q0)); tgt=w0[i0]*(1-r**t.get('pw',1.5)); k1=np.where(q>q0,tgt/np.maximum(w0,1e-6),1); k1[-1]=0; k1=np.minimum(k1,1.6)
        Ea=C+(Ea-C)*k1[:,None]; Eb=C+(Eb-C)*k1[:,None]
    W=np.linalg.norm(g.p(Ea[:,0],Ea[:,1])-g.p(Eb[:,0],Eb[:,1]),axis=1); Wm=W.max()
    u=np.linspace(-1,1,no)
    env=np.clip(W/Wm,0,1)**.8                                                # 厚度随宽度收
    if not (t.get('flat')): env[-1]=0
    root=np.clip(q/.12,0,1); root=root*root*(3-2*root)
    if t.get('inner') or t['step']in(5,7) and R[0,1]>.02 or t['step']==4: root=.35+.65*root
    ramp=lambda a,b:(lambda x:x*x*(3-2*x))(np.clip((q-a)/(b-a),0,1))
    lift=t['lift']*(ramp(*((.35,.8) if t['step']==6 else (.12,.55))) if R[0,1]<.02 else 1+0*q)                    # 根部同高并成一片，往下才分出前后
    if t['step']==4: lift=-2+(t['lift']+2)*ramp(.25,.75)
    PF=lambda x: t.get('puff',0)*np.maximum(ramp(.02,.14),.75*np.clip(x,0,1))*(.45+.55*(x+1)/2)*(1-ramp(.38,.62))      # 头带后面鼓起来
    if inner: lift=t['lift']-9*np.clip(1-q/.45,0,1)
    if t['step']==7: lift=-4+(t['lift']+4)*np.clip(q/.3,0,1)
    if t['step'] in(5,6) and R[0,1]>.03 and not inner and t.get('br',1):      # 分出来的尖：从底下那片里钻出来
        b0=np.clip(q/.38,0,1); b0=b0*b0*(3-2*b0); lift=-4+(t['lift']+4)*b0; k0=.25+.75*b0; Ea=C+(Ea-C)*k0[:,None]; Eb=C+(Eb-C)*k0[:,None]
    cur=t.get('fl',0)*np.clip((q-.62)/.38,0,1)**2+WS(C[:,0],C[:,1])*(.5 if inner else 1)+t.get('arc',0)*np.sin(np.pi*np.clip(q*1.05,0,1)**1.4)
    def pt(e,h): 
        s=e[:,1]; p=g.p(e[:,0],s); n=g.n(e[:,0],s); return p+n*((h+(SHO(p,e) if t['step']in(5,6) else 0))*MM)[:,None]
    at=lambda x: C+(Ea-C)*max(0,-x)+(Eb-C)*max(0,x)
    GR=lambda x,q: sum(dp*np.exp(-((x-gx)/.2)**2)*np.clip((q-.12)/.4,0,1) for gx,dp in t.get('gr',()))      # 大片上的浅沟
    if t.get('c3'):                                                                 # 从中分线翻出来的大片：横排控制点直接在空间里连成曲线
        nr=len(A)-1; X=u; PP=[];NN=[]
        for x in X:
            e=np.stack([M[i]+(A[i]-M[i])*max(0,-x)+(B[i]-M[i])*max(0,x) for i in range(nr)]); PP.append(g.p(e[:,0],e[:,1])); NN.append(g.n(e[:,0],e[:,1]))
        PP,NN=np.array(PP),np.array(NN); dk=d[:nr]; i2=3; NN[:,0]=NN[:,0]*.3+np.array([0,-.1,.9])
        ys=np.linspace(-.036,-.0721,12); ZT=PC(np.linspace(0,180,37),g.p(np.linspace(0,180,37),np.zeros(37))[:,2]); pa=np.linspace(85,60,12)
        L0=np.array([[0,y_,1.6135] for y_ in ys]); L0[:,2]=np.interp(-ys,-np.array(sorted([-.2]+[])) if 0 else [.0,.08],[g.p(np.array([95.]),np.array([0.]))[0,2],g.p(np.array([0.]),np.array([0.]))[0,2]]); L1=g.p(np.zeros(20),np.linspace(.004,B[0,1],20))
        ln=np.vstack([L0,L1]); dl=np.r_[0,np.cumsum(np.linalg.norm(np.diff(ln,axis=0),axis=1))]                # 根：沿中分线从后往前排开
        for j,x in enumerate(X): PP[j,0]=[np.interp((x+1)/2*dl[-1],dl,ln[:,c]) for c in range(3)]
        def pt(e,h,x=0):
            j=int(np.argmin(np.abs(X-x))); s=e[:,1]; p=g.p(e[:,0],s); n=g.n(e[:,0],s); f=np.clip((q-d[2])/(d[3]-d[2]),0,1)[:,None]; f=f*f*(3-2*f)
            p2=CS(dk[:5],PP[j][:5])(np.minimum(q,dk[4])); n2=CS(dk[:5],NN[j][:5])(np.minimum(q,dk[4])); p=p2*(1-f)+p*f; n=n2*(1-f)+n*f; n/=np.linalg.norm(n,axis=1,keepdims=True); sd=1 if A[1,0]<0 else -1; p[0,0]=.003*sd; n[0,0]=0
            return p+n*((h+SHO(p,e*0+[0,.0]) if 0 else h-4*(1-.8*max(0,x))*np.exp(-(p[:,0]/.014)**2))*MM)[:,None]
    ring=[]
    PT=lambda x:(lambda e,h:pt(e,h,x)) if t.get('c3') else pt
    for x in u: ring.append(PT(x)(at(x), PF(x)+lift+cur+t['th']*env*root*(1-abs(x)**2.3)-GR(x,q)*env*root))
    xi=[u[-2],0,u[1]] if no>=5 else [0]
    for x in xi: ring.append(PT(x)(at(x), PF(x)+lift+cur-t['inn']*env*root*(1-abs(x)**2)-.9*env))
    V=np.stack(ring,1); K=V.shape[1]                                         # (m+1,K,3)
    tip=not t.get('flat'); V=V.reshape(-1,3); F=[]
    n0=(m+1)*K
    if tip: V=np.vstack([V[:m*K],V[m*K:(m)*K+K].mean(0)[None]]); 
    for i in range(m):
        for j in range(K):
            a,b=i*K+j,i*K+(j+1)%K
            if tip and i==m-1: F.append((a,b,m*K))
            else: F.append((a,b,b+K,a+K))
    # 封口
    def capf(o):
        out=list(range(no)); inn=[no-1]+list(range(no,K))+[0]; T=[]; i=j=0                # 外排和内排之间铺三角
        while i<no-1 or j<len(inn)-1:
            if j>=len(inn)-1 or (i<no-1 and i/(no-1)<=j/(len(inn)-1)): T.append((out[i],out[i+1],inn[::-1][j])); i+=1
            else: T.append((out[i],inn[::-1][j+1],inn[::-1][j])); j+=1
        return [tuple(o+x for x in f) for f in T if len(set(f))==3]
    if t['step'] in(5,6) and R[0,1]<.01 and not inner: pass                              # 根部贴在中分线上，厚度为零，不封
    else: F+=[f[::-1] for f in capf(0)]
    if not tip: F+=capf(m*K)
    # 朝向
    mid_out=V[(m//2)*K+no//2]; fm=np.array(F[(m//2)*K+no//2]); nn=np.cross(V[fm[1]]-V[fm[0]],V[fm[2]]-V[fm[0]]); on=g.n(np.array([C[m//2,0]]),np.array([C[m//2,1]]))[0]
    if nn@on<0: F=[f[::-1] for f in F]
    uv=np.zeros((len(V),2)); lay=np.zeros(len(V)); us=list((u+1)/2)+[(x+1)/2 for x in xi]
    for i in range(m+1):
        for j in range(K):
            k=i*K+j
            if k<len(uv): uv[k]=(us[j],q[i]); lay[k]=1 if j>=no else 0
    if tip: uv[-1]=(.5,1)
    ow=np.interp(uv[:,1],[0,.7,.93,1],[1,1,.6,0]) if tip else np.interp(uv[:,1],[0,.9,1],[1,1,.8])
    sv=np.r_[np.repeat(C[:,1],K)][:len(V)]
    if tip: sv[-1]=C[-1,1]
    return dict(name=t['name'],V=V,F=F,uv=uv,under=lay,ow=ow*(.55 if t['step']==7 else .8 if inner else 1),inner=t.get('ia',inner),grp=t['grp'],step=t['step'],s=sv,K=K,m=m,no=no,C=g.p(C[:,0],C[:,1])+g.n(C[:,0],C[:,1])*((lift+cur)*MM)[:,None],W=Wm)

def band():
    ph=np.linspace(-72,72,41); top=PC([0,30,45,60,72],[.137,.147,.168,.205,.245]); bot=PC([0,30,45,60,72],[.238,.26,.293,.342,.39])
    w=np.array([0,.06,.35,.65,.94,1.]); hh=np.array([.0,2.6,3.4,3.4,2.6,.0]); V=[];uv=[]
    for i,p in enumerate(ph):
        s=top(abs(p))+(bot(abs(p))-top(abs(p)))*w; e=np.full(6,p); P=g.p(e,s); N=g.n(e,s); n=N.mean(0); n/=np.linalg.norm(n)
        # 截面拉直：带子横向是平的，不跟着头发鼓
        a,b=P[0],P[-1]; Q=a+(b-a)*w[:,None]; bow=((P-Q)@n)[:,None]*n*.75
        sink=-9*np.clip((abs(p)-56)/16,0,1)**1.3
        Q=Q+bow+n*((BL+hh+sink-np.array([1.8,1.4,.6,0,0,0]))*MM)[:,None]; V+=list(Q); V.append(Q[4]-n*.0045); V.append(Q[1]-n*.0045); uv+=[(x,i/40) for x in w]+[(.9,i/40),(.1,i/40)]
    K=8;F=[(i*K+j,i*K+(j+1)%K,(i+1)*K+(j+1)%K,(i+1)*K+j) for i in range(40) for j in range(K)]; V=np.array(V)
    F+=[(0,7,1),(1,7,6),(1,6,4),(1,4,3),(1,3,2),(4,6,5)]; b=40*K; F+=[tuple(b+x for x in f[::-1]) for f in F[-6:]]
    nn=np.cross(V[F[8*20+2][1]]-V[F[8*20+2][0]],V[F[8*20+2][2]]-V[F[8*20+2][0]])
    if nn[1]>0: F=[f[::-1] for f in F]
    n=len(V); return dict(name='头带',V=V,F=F,uv=np.array(uv),under=np.zeros(n),ow=np.ones(n),inner=0,grp='head',step=8,s=np.zeros(n),K=K,m=40,col=(.95,.95,.95))
BL=3.2
def cap():
    ph=np.linspace(-180,180,37)[:-1]; end=PC([0,60,75,88,100,115,140,180],[.27,.33,.42,.44,.56,.78,.86,.88]); r=np.linspace(.01,1,12); V=[];uv=[]
    for p in ph:
        s=end(abs(p))*r; V+=list(g.p(np.full(12,p),s)); uv+=[(p/360+.5,x) for x in r]
    F=[(i*12+j,((i+1)%36)*12+j,((i+1)%36)*12+j+1,i*12+j+1) for i in range(36) for j in range(11)]; V=np.array(V); f=F[5]; nn=np.cross(V[f[1]]-V[f[0]],V[f[2]]-V[f[0]])
    if nn@(V[f[0]]-np.array([0,0,1.45]))<0: F=[f[::-1] for f in F]
    n=len(V); return dict(name='衬底',V=V,F=F,uv=np.array(uv),under=np.zeros(n),ow=np.zeros(n),inner=1,grp='head',step=6,s=np.zeros(n),K=12,m=36,cap=1,col=(.12,.12,.12))
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def weights(s):
    v,g_=s['s'],s['grp']; n=len(s['V'])
    if g_=='head' or s.get('cap'): return {'head':np.ones(n)}
    if g_=='bang': b=sm(.27,.52,v); return {'head':1-b,'bang':b}
    b=sm(.30,.55,v); c=sm(.62,.88,v); return {'head':1-b,g_:b*(1-c),g_+'b':b*c}
def bones(S):
    import json; o={}
    grp={'hairR0':-75,'hairR1':-98,'hairB2':-134,'hairB1':180,'hairB0':134,'hairL1':98,'hairL0':74}
    P=lambda ph,t:[round(float(x),4) for x in (g.p(np.array([float(ph)]),np.array([t]))-g.n(np.array([float(ph)]),np.array([t]))*.002)[0]]
    o['bang']=dict(head=P(0,.24),tail=P(2,.60),parent='head')
    for k,ph in grp.items(): o[k]=dict(head=P(ph,.32),tail=P(ph,.68),parent='head'); o[k+'b']=dict(head=P(ph,.68),tail=P(ph,1.0),parent=k)
    for b in o.values(): b['web']={e:[b[e][0],b[e][2],-b[e][1]] for e in('head','tail')}
    json.dump(dict(说明='head/tail 为 Blender 世界坐标（Z 上，脸朝 -Y，米）；web 为网页坐标 (x,z,-y)。hairL0/R0 前鬓，L1/R1 耳后侧发，B0 左后，B1 正后，B2 右后；带 b 的是第二节',bones=o),open('bones.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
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
        if t['step'] in(4,5,6) and not t.get('inner') and '尖' not in t['name'] and '耳' not in t['name']: o.append(strand(dict(t,lift=0,th=.6,inn=.2,fl=0,puff=0,gr=())))
    return o
if __name__=='__main__':
    a=sys.argv[1] if len(sys.argv)>1 else '9'; S=capshell() if a=='2' else flat() if a=='3' else allstr(int(a)); tri=sum(sum(len(f)-2 for f in s['F']) for s in S); 
    for x in S: x['wt']=weights(x); x.update(col=table.COL[x['name']]) if x['name'] in table.COL else None
    bones(S); print(len(S),'片',tri,'三角面'); pickle.dump(S,open('tmp/strands.pkl','wb'))
