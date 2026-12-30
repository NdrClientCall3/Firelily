# 简单形体的骨架：每根骨一个物体，原点放在近端关节上，左右各一份（_L 是她的左边 +X）
import bpy,numpy as np,抬
def mesh(nm,V,F,org,col,mt):
    org=np.array(org,float); me=bpy.data.meshes.new(nm); me.from_pydata((np.asarray(V)-org).tolist(),[],F); me.validate(); me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); me.materials.append(mt); o=bpy.data.objects.new(nm,me); o.location=org; col.objects.link(o)
    import bmesh; b=bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(me); b.free(); return o
def loftF(m,n): return [[i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j] for i in range(m-1) for j in range(n)]+[list(range(n))[::-1],[(m-1)*n+j for j in range(n)]]
def tube(pts,rad,n=12,sub=6):
    P=np.array(pts,float); R=np.array(rad,float); k=np.arange(len(P)); g=np.linspace(0,len(P)-1,(len(P)-1)*sub+1); T=[]
    for a in range(3):                                        # Catmull-Rom
        q=P[:,a]; q=np.r_[2*q[0]-q[1],q,2*q[-1]-q[-2]]; i=np.minimum(g.astype(int),len(P)-2); u=g-i; T.append(.5*((2*q[i+1])+(q[i+2]-q[i])*u+(2*q[i]-5*q[i+1]+4*q[i+2]-q[i+3])*u**2+(3*q[i+1]-q[i]-3*q[i+2]+q[i+3])*u**3))
    C=np.stack(T,1); r=np.interp(g,k,R); t=np.gradient(C,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; ref=np.array([0,1,0.]) if abs(t[:,1]).mean()<.8 else np.array([1.,0,0]); u=np.cross(t,ref); u/=np.linalg.norm(u,axis=1)[:,None]; v=np.cross(t,u); a=np.linspace(0,2*np.pi,n,endpoint=False)
    C=np.r_[C[:1]-t[:1]*r[0]*.5,C,C[-1:]+t[-1:]*r[-1]*.5]; r=np.r_[r[0]*.6,r,r[-1]*.6]; u=np.r_[u[:1],u,u[-1:]]; v=np.r_[v[:1],v,v[-1:]]
    V=(C[:,None]+r[:,None,None]*(np.cos(a)[None,:,None]*u[:,None]+np.sin(a)[None,:,None]*v[:,None])).reshape(-1,3); return V,loftF(len(C),n)
def shift(*L):
    v,f=join(*L); v=v.copy(); v[:,1]+=.005; return v,f      # 肩胛跟着上背往后
def ball(c,r,n=12):
    h=np.linspace(-1,1,9)*np.pi/2*.97; a=np.linspace(0,2*np.pi,n,endpoint=False); return np.array(c)+np.stack([np.cos(h)[:,None]*np.cos(a)*r[0],np.cos(h)[:,None]*np.sin(a)*r[1],np.sin(h)[:,None]*np.ones(n)*r[2]],2).reshape(-1,3),loftF(9,n)
def rings(T,n=24,tilt=0.):
    a=np.linspace(0,2*np.pi,n,endpoint=False); V=[]
    for z,w,yf,yb in T: V.append(np.stack([w*np.cos(a),(yf+yb)/2+(yb-yf)/2*np.sin(a),z+tilt*((yb-yf)/2*np.sin(a))],1))      # tilt>0：后高前低
    return np.concatenate(V),loftF(len(T),n)
def join(*L):
    V=[];F=[];k=0
    for v,f in L: V.append(v); F+=[[i+k for i in q] for q in f]; k+=len(v)
    return np.concatenate(V),F
脊=[('颈',7,(1.322,-.003),(1.268,.013)),('胸',12,(1.257,.018),(1.035,.021)),('腰',5,(1.012,.015),(.920,.010))]
def spineY(z): return np.interp(z,[.815,.85,.88,.915,.958,1.012,1.071,1.129,1.184,1.227,1.266,1.295,1.32],[.036,.034,.024,.012,.005,.010,.025,.0365,.037,.029,.014,.003,-.003])
def make(J):
    col=bpy.data.collections.new('骨架'); bpy.context.scene.collection.children.link(col); mt=bpy.data.materials.new('bone'); mt.diffuse_color=(.93,.88,.74,1); O=[]; j={k:np.array(v,float) for k,v in J.items()}
    add=lambda nm,g,org:O.append(mesh(nm,g[0],g[1],org,col,mt))
    add('骨_胸廓',rings([(float(抬.躯(a)),b,c,d) for a,b,c,d in [(1.206,.030,-.030,.030),(1.190,.046,-.043,.043),(1.165,.061,-.058,.051),(1.130,.074,-.076,.055),(1.090,.082,-.084,.053),(1.050,.083,-.083,.045),(1.018,.078,-.076,.034),(.998,.069,-.060,.027),(.985,.056,-.034,.024)]],tilt=.14),j['胸'])
    add('骨_骨盆',join(rings([(.932,.066,-.036,.017),(.920,.077,-.052,.027),(.895,.079,-.059,.036),(.865,.073,-.057,.043),(.835,.068,-.051,.043),(.808,.056,-.046,.031),(.788,.034,-.038,.012)],tilt=.16)),j['盆'])
    for nm,n,a,b in 脊:
        for i in range(n):
            z=a[0]+(b[0]-a[0])*i/(n-1); y=spineY(z); w={'颈':.0085,'胸':.010,'腰':.0125}[nm]; h=abs(a[0]-b[0])/(n-1)*.40; add(f'骨_{nm}椎{i+1}',join(ball((0,y,z),(w,w*.85,h)),ball((0,y+w*1.25,z-h*.4),(w*.28,w*.9,h*.55))),(0,y,z))
    add('骨_骶骨',tube([(0,spineY(.903),.903),(0,spineY(.87),.87),(0,.040,.835),(0,.034,.812)],[.017,.015,.010,.005]),(0,spineY(.903),.903))
    S,E,W,H,K,A=j['肩'],j['肘'],j['腕'],j['髋'],j['膝'],j['踝']; d=(W-E)/np.linalg.norm(W-E); fr=np.array([0,-1,0])+d*d[1]; fr/=np.linalg.norm(fr)
    L={'锁骨':(tube([(.012,-.034,1.199),(.035,-.035,1.202),(.062,-.024,1.201),(.090,-.006,1.189)],[.0065,.0048,.0045,.0052]),j['锁']),
     '肩胛':(shift(tube([(.044,.040,1.160),(.050,.043,1.120),(.058,.040,1.078)],[.005,.005,.005]),tube([(.058,.040,1.078),(.076,.032,1.115),(.092,.017,1.158)],[.005,.006,.008]),tube([(.046,.041,1.155),(.070,.036,1.176),(.098,.014,1.184)],[.004,.0045,.0055]),tube([(.052,.039,1.140),(.066,.035,1.135),(.080,.028,1.140)],[.0035,.0045,.004]),tube([(.052,.041,1.115),(.062,.037,1.108),(.071,.033,1.112)],[.0035,.004,.0035])),(.092,.012,1.160)),
     '肱骨':(join(tube([S+(E-S)*t for t in(0,.12,.5,.88,1)],[.012,.0105,.0080,.0085,.0110]),ball(S+[-.003,0,0],(.0145,.0145,.0145)),tube([E-[.015,0,-.004],E+[.013,0,.005]],[.0075,.0075])),S),
     '尺骨':(tube([E+[-.004,.012,.012],E+d*.02+fr*-.007+[-.004,0,0],E+(W-E)*.5-fr*.0085,W-fr*.010-d*.004],[.0075,.0078,.0055,.0050]),E),
     '桡骨':(tube([E+d*.012+fr*.008+[.006,0,0],E+(W-E)*.45+fr*.0085+[.004,0,0],W+fr*.0065-d*.004],[.0070,.0055,.0085]),E),
     '手块':(tube([W+d*.004,W+d*.03,W+d*.07],[.010,.013,.010]),W),
     '股骨':(join(ball(H,(.0165,.0165,.0165)),tube([H,H+[.016,.003,-.002],H+[.028,.006,-.012]],[.010,.0095,.0115]),tube([H+[.027,.006,-.008],H+[.023,.000,-.06],(.073,-.016,.63),(.0645,-.018,.50),K+[0,.002,.012]],[.0135,.0115,.0105,.0115,.0165]),ball(K+[-.012,.004,.004],(.0125,.018,.014)),ball(K+[.012,.004,.004],(.0125,.018,.014))),H),
     '髌骨':(ball(K+[0,-.027,.006],(.0115,.0060,.0125)),K),
     '胫骨':(join(tube([K+[0,.002,-.013],K+[-.001,-.002,-.045],(.0585,-.012,.27),(.0575,-.001,.14),A+[-.003,-.002,.012]],[.0195,.0135,.0095,.0085,.0125]),ball(A+[-.0150,-.002,.006],(.0055,.007,.012))),K),
     '腓骨':(tube([K+[.019,.014,-.028],(.077,.006,.27),(.0755,.008,.14),A+[.0155,.004,-.002]],[.0065,.0045,.0048,.0062]),K),
     '足块':(join(tube([A+[0,.014,-.030],A+[0,-.006,-.018],A+[.001,-.045,-.040],A+[.003,-.090,-.060]],[.018,.016,.013,.008])),A)}
    for nm in('锁骨','肩胛'): (v,f),o=L[nm]; k=(0,0,抬.高); L[nm]=((v+k,f),np.array(o)+(k if nm=='肩胛' else 0))
    for nm,(g,o) in L.items():
        for s,m in(('L',1),('R',-1)): add('骨_'+nm+'_'+s,(g[0]*[m,1,1],g[1]),np.array(o,float)*[m,1,1])
    return col,O
