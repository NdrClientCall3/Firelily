# 脚部公用（在 Blender 里跑）。局部坐标毫米：u 往外侧、f 从跟往前、z 高，和 footbase.py 一致
from hand import *
TH=math.radians(7); CX,CY=65.,19.; TOE={1:(-20.5,198,-22,157,23.5),2:(-2,195.5,-3.5,161,14.5),3:(11,188,9.5,157,13.6),4:(23,178.5,21.5,150,13.0),5:(32.0,167,31.5,142,12.6)}
def pw(u,f,z): return np.array([CX+u*math.cos(TH)+(f-43)*math.sin(TH),CY+u*math.sin(TH)-(f-43)*math.cos(TH),z])/1e3
def dw(u,f,z): return pw(u,f,z)-pw(0,0,0)
def loc(p): p=np.array(p)*1e3; x,y=p[0]-CX,p[1]-CY; return np.array([x*math.cos(TH)+y*math.sin(TH),43+x*math.sin(TH)-y*math.cos(TH),p[2]])
class Foot(Hand):
    def put(s,n,u,f,z): s.v(n).co=Vector(pw(u,f,z))
    def nudge(s,ns,u,f,z): s.move(ns,dw(u,f,z))
    def gr(s,c,d,r,ign=None):
        """抓取，中心和位移都用脚的局部毫米；ign='u'/'f'/'z' 表示从那个方向看，整片一起拉"""
        c=np.array(c,float); d=dw(*d); k={'u':0,'f':1,'z':2}.get(ign)
        for v in s.bm.verts:
            q=loc(v.co)-c
            if k is not None: q[k]=0
            t=np.linalg.norm(q)/r
            if t<1: v.co+=Vector(d*(1-t*t)**2)
    def sm(s,c,r,k,it=1,lock=()): s.smooth(pw(*c),r/1e3,k,it,lock)
    def subname(s):
        """细分一档并应用：原点留名，边中点叫 '甲+乙'，面中点叫 '#…'"""
        s.bm.verts.index_update(); N=[v[s.L].decode() for v in s.bm.verts]; X=np.array([v.co[:] for v in s.bm.verts]); F=[[v.index for v in f.verts] for f in s.bm.faces]; M=[f.material_index for f in s.bm.faces]; E=list(cc.edges_of(F))
        nm=N+['+'.join(sorted((N[a],N[b]))) for a,b in E]+['#'+'+'.join(sorted(N[i] for i in f)) for f in F]; X,G=cc.subdiv(F,X); s.bm.clear(); s.L=s.bm.verts.layers.string.get('n') or s.bm.verts.layers.string.new('n'); V=[s.add(p,n) for p,n in zip(X,nm)]
        for k,g in enumerate(G): f=s.bm.faces.new([V[i] for i in g]); f.material_index=M[k//4]
def _lc(s,a,b,pre,t=.5):
    """Ctrl+R：从一条边出发，一路穿过对边，绕一整圈切开；t 从 a 往 b 算"""
    e=s.edge(a,b); st=e; L=[(s.v(a),s.v(b))]; f=e.link_faces[0]; x,y=s.v(a),s.v(b)
    while True:
        g=[q for q in f.edges if x not in q.verts and y not in q.verts][0]
        x2=[q for q in g.verts if any(k.other_vert(q) is x for k in q.link_edges if f in k.link_faces and x in k.verts)][0]; y2=g.other_vert(x2); x,y=x2,y2
        if g is st: break
        L.append((x,y)); f=[q for q in g.link_faces if q is not f]; assert f,'断在开口'; f=f[0]; assert len(L)<400
    P=[(p[s.L].decode(),q[s.L].decode()) for p,q in L]; s.cut(P,' '.join('%s%d'%(pre,i) for i in range(len(P))),t); return ['%s%d'%(pre,i) for i in range(len(P))]
Foot.loopcut=_lc
def side(u,z,w,pp,yaw=90): return (yaw,0,tuple(pw(0,99,z)*[1,1,1]) if u is None else tuple(pw(u[0],u[1],z)),w,w*.6,pp)
def FV(): return {'侧全':(90,0,(.065,-.035,.065),.24,.150,5000),'正全':(0,0,(.070,-.03,.069),.115,.160,5000),'顶全':(0,90,(.070,-.035,-1.88),.115,.235,4500)}
#                    s    顶z  底z   顶半宽 中半宽 底半宽 （半宽按趾宽的比例）
SEC=[(.00,26,2.0,.36,.47,.41),(.30,24.5,3.6,.36,.48,.41),(.57,23.0,.8,.38,.53,.42),(.81,19.3,-1.0,.39,.51,.37),(.985,14.2,1.8,.335,.37,.24)]
def tp(k,s,w,z,L=None):
    """脚趾 k 的局部坐标 → 世界。s 沿趾长（毫米），w 往外侧（毫米）"""
    tu,tf,ru,rf,W=TOE[k]; a,b=np.array([ru,rf-1.]),np.array([tu,tf-.8]); e=(b-a)/np.linalg.norm(b-a); n=np.array([e[1],-e[0]]); q=a+e*s+n*w; return pw(q[0],q[1],z)
def tl(k): tu,tf,ru,rf,W=TOE[k]; return float(np.hypot(tu-ru,tf-.8-rf+1.))
