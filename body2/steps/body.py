# D 段公用：底图取值、整圈缩放到底图、整身镜像细分、改名并入、整圈桥接（在 Blender 里跑）
from foot import *
PR=np.load(TMP+'prof.npz'); I_=lambda k,z:float(np.interp(z,PR['z'],PR[k])); AI=lambda k,x:float(np.interp(x-.108,PR['s'],PR[k])); AYC,AZC=-.004,1.183
G8=lambda p:[p+str(i) for i in range(1,9)]
def ring16(L): 
    r=[]
    for a,b in zip(L,L[1:]+L[:1]): r+=[a,'+'.join(sorted((a,b)))]
    return r
class Whole(Foot):
    def legring(s,ns,z,k=1.):
        """S：整圈排到底图这一高度的腿截面"""
        s.ellipse(ns,((I_('o',z)+I_('i',z))/2,(I_('f',z)+I_('b',z))/2),(I_('o',z)-I_('i',z))/2*k,(I_('b',z)-I_('f',z))/2*k,180)
    def armring(s,ns,x,k=1.): s.flat(ns,0,x); s.ellipse(ns,(AYC,AZC),AI('ah',x)/2*k,AI('av',x)/2*k,90,axes=(1,2))
    def submirror(s):
        """整身镜像着细分一档，再留半边；名字同 subname"""
        C=s.cen(); s.bm.verts.index_update(); N=[v[s.L].decode() for v in s.bm.verts]; X=np.array([v.co[:] for v in s.bm.verts]); F=[[v.index for v in f.verts] for f in s.bm.faces]; M=[f.material_index for f in s.bm.faces]; n=len(N)
        ix,sg,G,mp=cc.mirror(n,F,[i for i in range(n) if N[i] in C]); Y=X[ix]; Y[:,0]*=np.where(sg==0,0,sg); E=list(cc.edges_of(G)); NN=[N[i] for i in ix]
        nm=NN+['+'.join(sorted((NN[a],NN[b]))) for a,b in E]+['#'+'+'.join(sorted(NN[i] for i in f)) for f in G]; Z,H=cc.subdiv(G,Y); H=H[:4*len(F)]; use=sorted({i for f in H for i in f}); s.bm.clear(); s.L=s.bm.verts.layers.string.get('n') or s.bm.verts.layers.string.new('n'); V={}
        for i in use: p=Z[i].copy(); p[0]=0 if abs(p[0])<1e-9 else p[0]; V[i]=s.add(p,nm[i])
        s._c={nm[i] for i in use if Z[i][0]<1e-9 and Z[i][0]>-1e-9}
        for k,g in enumerate(H): f=s.bm.faces.new([V[i] for i in g]); f.material_index=M[k//4]
    def absorb(s,o,pre):
        m={v:s.add(v.co,pre+v[o.L].decode()) for v in o.bm.verts}
        for f in o.bm.faces: s.bm.faces.new([m[v] for v in f.verts]).material_index=f.material_index
    def bridge(s,A,B,mat=1):
        """两圈点数相同、顺序相同，逐面桥接"""
        n=len(A); assert n==len(B)
        for i in range(n): j=(i+1)%n; s.face([A[i],A[j],B[j],B[i]]).material_index=mat
    def sectx(s,rows,k): pass
    def inflate(s,c,r,k,ign=None):
        s.bm.normal_update(); c=np.array(c,float)
        for v in s.bm.verts:
            q=vv(v.co)-c
            if ign is not None: q[ign]=0
            t=np.linalg.norm(q)/r
            if t<1: v.co+=v.normal*k*(1-t*t)**2; s.clip(v)
FULL={'正全':(0,0,(0,0,.80),1.42,1.66,900),'侧全':(90,0,(0,0,.80),.50,1.66,900)}
def midrow(A,B,closed=True):
    """低面两圈之间、细分后多出来的那一圈的点名"""
    n=len(A); r=[]
    for i in range(n if closed else n-1): j=(i+1)%n; r+=['+'.join(sorted((A[i],B[i]))),'#'+'+'.join(sorted((A[i],A[j],B[i],B[j])))]
    return r if closed else r+['+'.join(sorted((A[-1],B[-1])))]
def openrow(L):
    r=[]
    for a,b in zip(L,L[1:]): r+=[a,'+'.join(sorted((a,b)))]
    return r+[L[-1]]
def _fit(s,ns,k=1.02,leg=True,x=True,y=True):
    """S + G：整圈（或躯干半圈）只做缩放和平移，左右、前后最外的点落到底图；k 是给再细分一档留的量"""
    V=[s.v(n) for n in ns]; P=np.array([v.co[:] for v in V]); o,i=P[P[:,0].argmax()],P[P[:,0].argmin()]; f,b=P[P[:,1].argmin()],P[P[:,1].argmax()]
    tf,tb=I_('f',f[2]),I_('b',b[2]); c=(tf+tb)/2; h=(tb-tf)/2*k; to=I_('o',o[2]); ti=I_('i',i[2]) if leg else 0
    if leg: m=(to+ti)/2; w=(to-ti)/2*k; to,ti=m+w,m-w
    else: to*=k
    for v in V:
        if x: v.co.x=ti+(v.co.x-i[0])*(to-ti)/(o[0]-i[0]) if leg else v.co.x*to/o[0]
        if y: v.co.y=c+(v.co.y-(f[1]+b[1])/2)*h/((b[1]-f[1])/2)
        s.clip(v)
Whole.fit=_fit
def _afit(s,ns,k=1.02):
    V=[s.v(n) for n in ns]; P=np.array([v.co[:] for v in V]); x=P[:,0].mean(); 
    for a,key,cc0 in((1,'ah',AYC),(2,'av',AZC)):
        lo,hi=P[:,a].min(),P[:,a].max(); h=AI(key,x)/2*k
        for v in V: v.co[a]=cc0+(v.co[a]-(lo+hi)/2)*h/((hi-lo)/2)
Whole.afit=_afit
