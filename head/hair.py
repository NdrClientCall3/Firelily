# 头发占位，只用来检查像不像，不进成品：blender -b f.blend --python hair.py -- 皮肤深度.npz 输出.blend
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(H,'tools'))
import bpy,numpy as np; from bl import *
src,out=sys.argv[sys.argv.index('--')+1:][:2]; g=np.load(src); GX,GZ,GF=g['x'],g['z'],g['f']
def skin(x,z):
    i=np.clip((x-GX[0])/(GX[1]-GX[0]),0,len(GX)-1.001); j=np.clip((z-GZ[0])/(GZ[1]-GZ[0]),0,len(GZ)-1.001); a,b=int(i),int(j); u,v=i-a,j-b; return (GF[b,a]*(1-u)+GF[b,a+1]*u)*(1-v)+(GF[b+1,a]*(1-u)+GF[b+1,a+1]*u)*v
hx=lambda s:tuple((lambda v:v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4)(int(s[i:i+2],16)/255) for i in(0,2,4))+(1,)
def mat(n,c,back=None):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); o=t.nodes.new('ShaderNodeOutputMaterial'); e=t.nodes.new('ShaderNodeEmission'); t.links.new(e.outputs[0],o.inputs[0]); e.inputs[0].default_value=hx(c)
    if back: q=t.nodes.new('ShaderNodeNewGeometry'); x=t.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.inputs[6].default_value=hx(c); x.inputs[7].default_value=hx(back); t.links.new(q.outputs['Backfacing'],x.inputs[0]); t.links.new(x.outputs[2],e.inputs[0])
    return m
hair=mat('hair占位','E9C97F','C2935A'); band=mat('band占位','FAFAF8','D8DAE2'); ink=bpy.data.materials['outline']; line=mat('线占位','6B4A2C')
def add(n,V,F,m,hull=0):
    o=mesh(n,np.array(V,float),F,mirror=False,sub=0); o.data.materials.append(m)
    if hull: 
        o.data.materials.append(ink); s=o.modifiers.new('边','SOLIDIFY'); s.thickness=hull*S; s.offset=1; s.use_flip_normals=True; s.material_offset=1; s.use_rim=False
    return o
Zs=[458,452,440,418,377,335,290,252,168,85,22,-20]; A=[0,45,85,126,176,206,220,230,240,240,224,206]
def sm(z,X,Y):                                            # 平滑插值：在折线上取邻域平均
    h=np.array([-14,-9,-4,0,4,9,14.]); k=np.minimum(1,np.maximum(0,(458-np.asarray(z,float))/20)); return sum(np.interp(np.asarray(z,float)+d*k,X,Y) for d in h)/7
a_=lambda z:np.where(np.asarray(z)>330,206*np.sqrt(np.maximum(0,1-(np.maximum(0,np.asarray(z)-300)/158.)**2.2)),sm(z,Zs[::-1],A[::-1])); bk=lambda z:sm(z,[-20,22,85,168,252,335,377,418,440,452,458],[150,160,172,184,190,180,156,112,76,40,0]); bf=lambda z:sm(z,[-20,85,150,210,270,335,377,418,440,452,458],[118,128,140,168,200,204,184,136,92,50,0])
def surf(ph,z,off=0): c=np.cos(ph); return ((a_(z)+off)*np.sin(ph),14+(bf(z) if c>0 else bk(z))*c+off*c,z+off*.3)
n=180; ph=np.linspace(-np.pi,np.pi,n+1); R=np.r_[np.linspace(457.9,440,8),np.linspace(436,372,14)]
V=[surf(p,z) for z in R for p in ph]; F=[[i*(n+1)+k,i*(n+1)+k+1,(i+1)*(n+1)+k+1,(i+1)*(n+1)+k] for i in range(len(R)-1) for k in range(n)]
add('发顶',V,F,hair,2.4)
p0=.60; q=np.linspace(p0,2*np.pi-p0,241); saw=np.array([0,.55,.2,.9,.35,.7,.1,1,.45,.8,.25,.6]); tri=lambda u:1-abs(2*(u%1)-1)
end=lambda p:-16+30*(1-tri(p*3.3+.2))**1.5+12*saw[int(p*3.3+.2)%12]
m=26; V=[];
for i in range(m+1):
    for p in q: w=(p-p0)/(2*np.pi-2*p0); w=min(w,1-w); e0=end(p)+60*max(0,1-w/.05)**1.2; V.append(surf(p,372+(e0-372)*i/m))
add('后发',V,[[i*241+k,i*241+k+1,(i+1)*241+k+1,(i+1)*241+k] for i in range(m) for k in range(240)],hair,2.4)
def piece(n,L,Rr,off0=16,off1=9):
    """两条边线 (x,Z) 从上到下，贴着额头前方"""
    L,Rr=np.array(L,float),np.array(Rr,float); t=np.linspace(0,1,22); s=lambda P:np.stack([np.interp(t,np.linspace(0,1,len(P)),P[:,k]) for k in(0,1)],1); L,Rr=s(L),s(Rr); V=[]
    for a,b,u in zip(L,Rr,t):
        for w in (0,.25,.5,.75,1):
            x,z=a*(1-w)+b*w; top=surf(np.arcsin(np.clip(x/a_(min(z,372)),-1,1)),372)[1]; f=skin(x,z)+(off0*(1-u)+off1*u)+4*np.sin(np.pi*w); k=np.clip((z-300)/72,0,1); V.append((x,f*(1-k)+max(top,f)*k,z))
    F=[[i*5+k,i*5+k+1,(i+1)*5+k+1,(i+1)*5+k] for i in range(21) for k in range(4)]; o=add(n,V,F,hair)
    for sd in (0,4):                                               # 边线
        P=np.array([V[i*5+sd] for i in range(22)]); d=np.array([1.3 if sd==0 else -1.3,0,0]); W=[]; [W.extend([p+[0,.6,0]-d*.5,p+[0,.6,0]+d*.5]) for p in P]; add(n+'线%d'%sd,W,[[2*i,2*i+1,2*i+3,2*i+2] for i in range(21)],line)
piece('刘海2',[(-138,372),(-132,300),(-112,240),(-98,192)],[(-72,372),(-78,300),(-90,240),(-98,192)])
piece('刘海3',[(-78,372),(-74,300),(-58,240),(-36,191)],[(-20,372),(-26,300),(-32,240),(-36,191)],15,8)
piece('刘海3b',[(-30,372),(-32,300),(-28,235),(-12,193)],[(0,372),(-6,300),(-10,240),(-12,193)],14,7)
piece('刘海4',[(-24,372),(-22,300),(-16,235),(-10,199)],[(42,372),(38,300),(32,240),(29,197)],17,10)
piece('刘海5',[(36,372),(34,300),(38,240),(47,193)],[(76,372),(66,300),(54,240),(47,193)],15,8)
piece('刘海6',[(70,372),(68,300),(86,240),(110,192)],[(136,372),(130,300),(118,240),(110,192)])
for s in(-1,1): 
    a,b=[(s*146,372),(s*150,280),(s*142,180),(s*113,93)],[(s*122,372),(s*124,280),(s*121,180),(s*113,93)]; piece('鬓%d'%s,a if s<0 else b,b if s<0 else a,22,12)
# 头带：发面上两个斜面之间的一条
V=[];
for p in np.linspace(-.62,.62,121):
    for w in(0,.33,.67,1): u=np.cos(p); zc=388-95*p*p; V.append(surf(p,zc+(w-.5)*46*(.75+.25*u),6))
add('头带',V,[[i*4+k,i*4+k+1,(i+1)*4+k+1,(i+1)*4+k] for i in range(120) for k in range(3)],band,2.)
# 两侧压在头带外面的一大片侧发
for sd in(-1,1):
    V=[]
    for i in range(41):
        t=i/40; z=452-(452-(-8))*t; p1=np.interp(t,[0,.12,.3,.55,.8,1],[.25,.52,.70,.80,.86,1.0]); p2=np.interp(t,[0,.3,1],[1.3,1.5,1.45])
        for w in np.linspace(0,1,9): p=p1*(1-w)+p2*w; V.append(surf(sd*p,z+(t**8)*(-26*np.sin(np.pi*w)),(9*np.sin(np.pi*min(1,.25+w))+3)*min(1,t/.35)-2.5*max(0,1-t/.1)))
    Fq=[[i*9+k,i*9+k+1,(i+1)*9+k+1,(i+1)*9+k] for i in range(40) for k in range(8)]; add('侧发%d'%sd,V,Fq if sd>0 else [f[::-1] for f in Fq],hair,2.2)
    for ph0 in (.95,1.18):
        W=[]
        for i in range(30): t=i/29; z=300-280*t; w=1.4*np.sin(np.pi*t)+.1; c=surf(sd*(ph0+.04*np.sin(3*t)),z,13); W+= [np.array(c)-[0,0,0],np.array(c)+[sd*w*.6,-w*.6,0]]
        add('发线',W,[[2*i,2*i+1,2*i+3,2*i+2] for i in range(29)],line)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out),compress=True)
