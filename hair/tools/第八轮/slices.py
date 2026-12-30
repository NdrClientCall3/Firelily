# 水平切片：头和头发在各高度的截面。python slices.py 输出.png [pkl]  ；同时打印各朝向的半宽
import sys,pickle,json,numpy as np; sys.path.insert(0,'tools')
from PIL import Image,ImageDraw
Z=dict(头顶下=1.600,头带=1.565,额=1.500,眉=1.450,眼=1.410,耳垂=1.365,嘴=1.335,下巴=1.300,发尾=1.275)
def tris(V,F): 
    o=[]
    for f in F: o+=[(f[0],f[i],f[i+1]) for i in range(1,len(f)-1)]
    return V[np.array(o)]
def cutz(T,z):
    d=T[:,:,2]-z; m=(d.min(1)<0)&(d.max(1)>0); T,d=T[m],d[m]; S=[]
    for t,e in zip(T,d):
        P=[t[i]+(t[(i+1)%3]-t[i])*(e[i]/(e[i]-e[(i+1)%3])) for i in range(3) if e[i]*e[(i+1)%3]<0]
        if len(P)==2: S.append((P[0][:2],P[1][:2]))
    return np.array(S) if S else np.zeros((0,2,2))
def load(p): return [(s['name'],tris(np.asarray(s['V'],float),s['F']),s) for s in pickle.load(open(p,'rb')) if s['name'] not in('衬底',)]
def widths(S,yaws,skip=('碎',)):
    """每个朝向：图左、图右到中轴的距离（毫米）"""
    o={}
    for y in yaws:
        t=np.radians(y); r=np.array([np.cos(t),-np.sin(t)]); o[y]={}
        for k,z in Z.items():
            q=[cutz(T,z)@r for n,T,_ in S if not n.startswith(skip)]; q=np.concatenate([x.ravel() for x in q]) if q else np.zeros(0); o[y][k]=(round(q.min()*1000,1),round(q.max()*1000,1)) if len(q) else None
    return o
if __name__=='__main__':
    out=sys.argv[1]; S=load(sys.argv[2] if len(sys.argv)>2 else 'tmp/strands.pkl'); H=np.load('tools/headtri.npz')['T']; zs=[1.50,1.45,1.41,1.385,1.365,1.335,1.31,1.29]; N=520; K=N/.44
    I=Image.new('RGB',(N*4,N*2),(250,250,250)); d=ImageDraw.Draw(I)
    for i,z in enumerate(zs):
        ox,oy=(i%4)*N+N/2,(i//4)*N+N/2; f=lambda p:(ox+p[0]*K,oy+p[1]*K)       # 俯视，脸朝上
        for a,b in cutz(H,z): d.line([f(a),f(b)],fill=(230,120,90),width=3)
        for n,T,s in S:
            c=(90,90,90) if s.get('inner',0) or n.startswith('短') else (200,0,200) if n.startswith('碎') else (30,60,200) if s['K']%2 else (0,130,60)
            for a,b in cutz(T,z): d.line([f(a),f(b)],fill=c,width=2)
        d.text((ox-N/2+8,oy-N/2+8),'z=%.3f'%z,fill=(0,0,0))
        for g in (-.15,.15): d.line([f((g,-.2)),f((g,.2))],fill=(220,220,220)); d.line([f((-.2,g)),f((.2,g))],fill=(220,220,220))
    I.save(out)
    if len(sys.argv)<=3:
        for tag,sk in (('主体',('碎',)),('含飘发',())):
            for y,w in widths(S,(0,90,-30,-60,-120,180),sk).items(): print(tag,y,w)
