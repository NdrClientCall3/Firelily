# 最后一次形状补正：只挪点。膝、肘、脖根；头副本只动原来动过的脖子点；另加"细线"（膝窝两笔、肘窝一笔）
import sys; sys.path.insert(0,'G:/Firelily_game/model3d/body2/steps'); from body import *; import shutil; from mathutils.bvhtree import BVHTree
V0=TMP+'v1/'; BF='火莉莉_身体_未绑定.blend'; HF='火莉莉_头_收脖.blend'
b=Whole('36F'); b.cen(); b.bm.verts.index_update(); b.bm.normal_update(); R=lambda A:ring16(G8(A)); M=lambda A,C:midrow(G8(A),G8(C)); NN={v[b.L].decode():v.normal.copy() for v in b.bm.verts}; P0=np.array([v.co[:] for v in b.bm.verts])
def off(row,d):
    """一圈里按列号沿法线挪，单位毫米；列号：腿 4 前 8 外 12 后 0 内；臂 4 前（肘窝）12 后（肘尖）0 外 8 内"""
    for c,k in d.items(): v=b.v(row[c%16]); v.co+=NN[row[c%16]]*(k/1e3)
# ---- 膝：圆角方的膝头，上下各收一点，两侧略凹；膝窝一道浅横折，两侧各一条筋 ----
off(R('I'),{4:-2.6,3:-1.9,5:-1.9,2:-1.2,6:-1.2, 12:.3,10:1.2,14:1.2})
off(M('I','J'),{4:5.0,3:5.4,5:5.4,2:-3.2,6:-3.2,1:-1.2,7:-1.2, 12:-.8,11:.4,13:.4,10:2.2,14:2.2})
off(R('J'),{4:5.2,3:5.6,5:5.6,2:-3.4,6:-3.4,1:-1.3,7:-1.3, 12:-4.4,11:-3.0,13:-3.0,10:2.2,14:2.2})
off(M('J','L'),{4:-2.4,3:-3.0,5:-3.0,2:-1.6,6:-1.6, 12:1.1,11:1.0,13:1.0,10:.4,14:.4})
off(R('L'),{4:1.4,3:.3,5:.3})
# ---- 肘：后面一个小骨点，肘窝一道浅折，前臂从肘下鼓起再收细 ----
off(R('Ea'),{12:-.9,11:-.4,13:-.4,4:.5}); off(M('Ea','E'),{12:2.6,11:.1,13:.1,4:-.8,3:-.4,5:-.4,0:-.5,8:-.5})
off(R('E'),{12:5.0,11:.8,13:.8,10:-.5,14:-.5,4:-2.8,3:-1.7,5:-1.7,0:-.9,8:-.9}); off(M('E','Eb'),{12:2.2,11:-.3,13:-.2,4:-1.0,3:-.5,5:-.5,0:-.5,8:-.5})
off(R('Eb'),{12:-2.0,11:-1.0,13:-1.0,4:1.1,3:.9,5:.9}); off(M('Eb','Fb'),{0:1.0,15:.8,1:.8,8:1.0,7:.8,9:.8,4:1.2,3:1.0,5:1.0,12:-.3}); off(R('Fb'),{0:1.2,15:1.0,1:1.0,8:1.2,7:1.0,9:1.0,4:.9,3:.8,5:.8})
# ---- 脖根：后颈、前颈补到底图；然后每一列从头到身体顺成一条曲线 ----
bpy.ops.wm.open_mainfile(filepath=V0+HF); hd=bpy.data.objects['头']; me=hd.data; X=np.array([v.co[:] for v in me.vertices]); E={}
for p in me.polygons:
    for e in p.edge_keys: E[e]=E.get(e,0)+1
nb={}
for a,c in E: nb.setdefault(a,[]).append(c); nb.setdefault(c,[]).append(a)
row=sorted([v for v in {v for e,c in E.items() if c==1 for v in e} if X[v,2]<1.268],key=lambda v:np.arctan2(X[v,0],-(X[v,1]+.0109))); H=[row]; seen=set(row)
for _ in range(4): row=[[q for q in nb[v] if q not in seen][0] if len([q for q in nb[v] if q not in seen])==1 else min([q for q in nb[v] if q not in seen],key=lambda q:abs(np.arctan2(X[q,0],-(X[q,1]+.0109))-np.arctan2(X[v,0],-(X[v,1]+.0109)))) for v in H[-1]]; assert len(set(row))==17; seen|=set(row); H.append(row)
allow=set(json.load(open(MD+'body2/火莉莉_头_收脖_改动.json',encoding='utf8'))['物体']['头']['点序号']); assert set(H[0]+H[1]+H[2])<=allow
R5=['R%d'%i for i in range(5)]; N5=['N%d'%i for i in range(5)]; M9=midrow(R5,N5,False); N9=openrow(N5); e9=['e%d'%i for i in range(9)]; top=[]
for k in range(0,8,2): top+=[openrow(R5)[k],'u%d'%k,openrow(R5)[k+1],'u%d'%(k+1)]
top.append('R4'); C_=lambda n:np.array(b.v(n).co)
for i in range(9):
    c=math.cos(math.pi*i/8)
    for n,fr,bk in((e9[i],-.0026,.0034),(N9[i],-.0030,.0026)): b.v(n).co.y+=(fr if c>0 else bk)*c*c
ev,Nv=np.array([C_(n) for n in e9]),np.array([C_(n) for n in N9]); half=lambda A:np.array([A[j//2] if j%2==0 else (A[j//2]+A[j//2+1])/2 for j in range(17)]); ev,Nv=half(ev),half(Nv)
for j in range(1,17,2):                                                                                      # 奇数列取相邻两列中间时补回一点弧
    for A in(ev,Nv): c=np.array([0,-.0109]); A[j,:2]=c+(A[j,:2]-c)*1.018
D={}; put=lambda n,p:(setattr(b.v(n),'co',Vector(p)),b.clip(b.v(n)))
for j in range(17):
    Bj=X[H[0][j]]; dn=Bj-X[H[1][j]]; dn/=np.linalg.norm(dn); z=[X[H[4][j],2],X[H[3][j],2],X[H[2][j],2],X[H[1][j],2],Bj[2],Bj[2]-.0060,ev[j,2],Nv[j,2]]
    K=np.array([X[H[4][j]],X[H[3][j]],X[H[2][j]],X[H[1][j]],Bj,np.r_[(Bj+dn*.006)[:2],z[5]],ev[j],Nv[j]])*1e3; q=np.r_[0,np.cumsum(np.linalg.norm(np.diff(K,axis=0),axis=1))]; A=[]
    for i in range(1,7): h0,h1=q[i]-q[i-1],q[i+1]-q[i]; r=np.zeros(8); r[i-1]=2/(h0*(h0+h1)); r[i+1]=2/(h1*(h0+h1)); r[i]=-r[i-1]-r[i+1]; A.append(r*h0*h1/2)
    A=np.array(A); fr=[2,3,4,5]; fx=[0,1,6,7]; w=np.diag([.7,.7,1.6,.12]); S=np.linalg.lstsq(np.r_[A[:,fr],w],np.r_[-A[:,fx]@K[fx,:2],w@K[fr,:2]],rcond=None)[0]/1e3           # 弯曲小，同时每点贴住原位只许微动
    if j in(0,16): S[:,0]=0
    for q,i in((2,0),(1,1),(0,2)): D[H[q][j]]=np.r_[S[i]-X[H[q][j],:2],0]
    B0=np.r_[S[2],z[4]]; M0=np.r_[S[3],z[5]]; put(top[j],B0); at=lambda t,B0=B0,M0=M0:B0+(M0-B0)*t
    if j%2==0: put(M9[j//2],M0)
    if j%4==2: put('v%d'%((j-2)//2),at(.5))
    if j%4==1: put('s%d'%(j//4*2),at(.62))
    if j%4==3: put('t%d'%(j//4*2),at(.62))
old=X.copy(); mv=np.array(sorted(D)); print('INFO 头副本这次动的点',len(mv),'都在原来 59 点内',set(mv.tolist())<=allow,'最大 %.2f mm'%(max(np.linalg.norm(D[i]) for i in D)*1e3)); rep=json.load(open(MD+'body2/火莉莉_头_收脖_改动.json',encoding='utf8'))
for n in('头','描边壳','低面_备份'):
    m2=bpy.data.objects[n].data; Y=np.array([v.co[:] for v in m2.vertices]); d=np.linalg.norm(Y[:,None]-old[mv][None],axis=2); hit=np.where(d.min(1)<2e-4)[0]; al=set(rep['物体'][n]['点序号']); assert set(hit.tolist())<=al,(n,len(hit))
    for kd in [m2.vertices]+([k.data for k in m2.shape_keys.key_blocks] if m2.shape_keys else []):
        for i in hit: kd[i].co=[float(q) for q in np.array(kd[i].co[:])+D[int(mv[d[i].argmin()])]]
    rep['物体'][n]['第二次改动点数']=len(hit); m2.update(); print('INFO',n,'第二次动',len(hit))
bpy.ops.wm.save_as_mainfile(filepath=MD+'body2/'+HF,compress=True); rep['第二次']='脖根顺弧：只动上面点序号里的点，z 不动，xy 按每列弯曲最小重排；五个形变同样平移（steps/37.py）'; json.dump(rep,open(MD+'body2/火莉莉_头_收脖_改动.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
# ---- 写回成品：只改坐标，点序和面不变 ----
P1=np.array([v.co[:] for v in b.bm.verts]); bpy.ops.wm.open_mainfile(filepath=V0+BF); o=bpy.data.objects['身体']; m=o.data; Q=np.array([v.co[:] for v in m.vertices]); assert len(Q)==len(P0) and np.abs(Q-P0).max()<1e-6,'点序对不上'; F0=[tuple(p.vertices) for p in m.polygons]
m.vertices.foreach_set('co',P1.astype(np.float32).ravel()); m.update(); assert F0==[tuple(p.vertices) for p in m.polygons]; print('INFO 身体动了',int((np.abs(P1-P0).max(1)>1e-7).sum()),'点，最大 %.2f mm，点数 %d 面数 %d 不变'%(np.linalg.norm(P1-P0,axis=1).max()*1e3,len(P1),len(F0)))
# ---- 接缝法线：量细分后的真实法线，第二排沿法线微推 ----
with bpy.data.libraries.load(MD+'body2/'+HF) as (a_,t_): t_.objects=['头']
h2=t_.objects[0]; bpy.context.scene.collection.objects.link(h2); idx={v[b.L].decode():v.index for v in b.bm.verts}; row2=lambda j:[M9[j//2]] if j%4==0 else ['v%d'%((j-2)//2),M9[j//2]] if j%4==2 else ['s%d'%(j//4*2)] if j%4==1 else ['t%d'%(j//4*2)]
def nrm(q):
    dg=bpy.context.evaluated_depsgraph_get(); e=q.evaluated_get(dg); mm=e.to_mesh(); r=[(np.array(v.co),np.array(v.normal)) for v in mm.vertices if abs(v.co.z-1.266)<.0022]; e.to_mesh_clear(); return np.array([k[0] for k in r]),np.array([k[1] for k in r])
def near(T_,p): return T_[1][np.linalg.norm(T_[0]-p,axis=1).argmin()]
HN=nrm(h2); best=None
for it in range(40):
    BN=nrm(o); er=[]; mvs={}
    for j,n in enumerate(top):
        p=np.array(m.vertices[idx[n]].co); hn,bn=near(HN,p),near(BN,p); d=np.array(m.vertices[idx[row2(j)[-1]]].co)-p; t=d-hn*(d@hn); t/=np.linalg.norm(t); e=float(bn@t); er.append(math.degrees(math.acos(min(1,max(-1,bn@hn)))))
        for nn in row2(j): mvs[nn]=hn*e*np.linalg.norm(np.array(m.vertices[idx[nn]].co)-p)*.8
    if best is None or np.mean(er)<best[0]: best=(np.mean(er),max(er),[v.co.copy() for v in m.vertices])
    if it in(0,39): print('INFO 接缝法线 第%d轮 平均 %.2f 最大 %.2f'%(it,np.mean(er),max(er)))
    for nn,dv in mvs.items():
        v=m.vertices[idx[nn]]; q=np.array(v.co)+dv; q[0]=0 if abs(P0[idx[nn],0])<1e-7 else q[0]; v.co=Vector(q)
    m.update(); bpy.context.view_layer.update()
for v,c in zip(m.vertices,best[2]): v.co=c
m.update(); bpy.context.view_layer.update(); print('INFO 取最好一轮 平均 %.2f 最大 %.2f'%best[:2]); bpy.data.objects.remove(h2)
# ---- 细线：贴在细分后的表面上，中间宽两头尖 ----
dg=bpy.context.evaluated_depsgraph_get(); ev_=o.evaluated_get(dg); em=ev_.to_mesh(); T=BVHTree.FromPolygons([v.co.copy() for v in em.vertices],[tuple(p.vertices) for p in em.polygons]); VV,FF=[],[]
def stroke(pts,dr,w):
    """pts 大致走向（米），dr 往表面投的方向；宽 w 米"""
    pts=np.array(pts,float); t=np.linspace(0,1,25); a,c,d=pts; C=((1-t)**2)[:,None]*a+(2*t*(1-t))[:,None]*c+(t**2)[:,None]*d; L=[]
    for p in C: h,n,_,_=T.ray_cast(Vector(p-np.array(dr)*.08),Vector(dr)); assert h is not None; L.append((np.array(h),np.array(n)))
    n0=len(VV); tg=np.gradient(np.array([q[0] for q in L]),axis=0)
    for i,(h,n) in enumerate(L):
        s=np.cross(n,tg[i]); s/=np.linalg.norm(s); r=w/2*math.sin(math.pi*min(1,max(0,.04+.92*t[i])))**.7
        for g in(-1,0,1):
            q=h+s*r*g; hh,nn,_,_=T.find_nearest(Vector(q)); VV.append(np.array(hh)+np.array(nn)*.00012)
        if i: k=n0+3*i; FF.extend([(k-3,k-2,k+1,k),(k-2,k-1,k+2,k+1)])
for s in(1,-1):
    for x0,x1 in((.0385,.0410),(.0750,.0755)): stroke([(s*x0,0,.4905),(s*(x0+x1)/2-s*.0012,0,.478),(s*x1,0,.4665)],(0,-1,0),.0010)      # 膝窝两笔
    c=np.array([C_(q) for q in R('E')]); f=c[4]; a=c[2]*.5+c[3]*.5; d=c[6]*.5+c[5]*.5; mid=(a+d)/2+np.array([.0,0,-.0040]); stroke([[s*a[0],-.2,a[2]],[s*mid[0],-.2,mid[2]],[s*d[0],-.2,d[2]]],(0,1,0),.0010)              # 肘窝一笔
lm=bpy.data.meshes.new('细线'); lm.from_pydata([v.tolist() for v in VV],[],FF); mt=bpy.data.materials.new('mline'); mt.diffuse_color=(.42,.24,.18,1); lm.materials.append(mt); lo=bpy.data.objects.new('细线',lm); bpy.context.scene.collection.objects.link(lo); lm.update()
for p in lm.polygons:
    h,n,_,_=T.find_nearest(p.center)
    if p.normal.dot(n)<0: p.flip()
lm.update(); print('INFO 细线 点',len(VV),'面',len(FF),'离表面最远 %.3f mm'%(max(T.find_nearest(Vector(v))[3] for v in VV)*1e3)); ev_.to_mesh_clear()
bpy.ops.wm.save_as_mainfile(filepath=MD+'body2/'+BF,compress=True)
with bpy.data.libraries.load(MD+'body2/'+HF) as (a_,t_): t_.objects=['头']
h2=t_.objects[0]; bpy.context.scene.collection.objects.link(h2); dg=bpy.context.evaluated_depsgraph_get(); RR=[]
for q in(o,h2): mm=q.evaluated_get(dg).to_mesh(); Y=np.array([v.co[:] for v in mm.vertices]); Nn=np.array([v.normal[:] for v in mm.vertices]); s=set(); EE={}; [EE.__setitem__(e,EE.get(e,0)+1) for p in mm.polygons for e in p.edge_keys]; bd=sorted({v for e,c in EE.items() if c==1 for v in e if abs(Y[v,2]-1.266)<.002}); RR.append((Y[bd],Nn[bd]))
(A,NA),(B1,NB)=RR; d=np.linalg.norm(A[:,None]-B1[None],axis=2); an=np.degrees(np.arccos(np.clip((NA*NB[d.argmin(1)]).sum(1),-1,1))); print('INFO 接缝 最大距离 %.5f mm 法线夹角 平均 %.2f 最大 %.2f 宽 %.1f 厚 %.1f'%(d.min(1).max()*1e3,an.mean(),an.max(),np.ptp(A[:,0])*1e3,np.ptp(A[:,1])*1e3))
b2=[(round(float(v.co.y)*1e3,1),round(float(v.co.z)*1e3,1),round(I_('b',v.co.z)*1e3,1)) for v in m.vertices if abs(v.co.x)<1e-7 and v.co.y>0 and 1.21<v.co.z<1.267]; print('INFO 后颈 (模型y,z,底图y)',b2)
