# 绑定和属性，一次做完：-- 结果名前缀 输出.blend [pose]    环境：BOUND=已绑定身体.blend BOBJ=身体对象 AOBJ=骨架对象
# 每件一个对象（以后能换）；裙片、腰头、安全裤是一个对象、三种材质，拆不开。
# 属性：_ON 描边方向×粗细，_SB 明暗偏置（.5 中性），_BK 描边后推，_PN 代理法线；权重每点最多 4 根；上衣带 up/fw，裤类带 hip 修正形变
import sys,os,json; sys.path.insert(0,'G:/Firelily_game/model3d/clothes/tools'); from lib import *; import shade,skirt as sk,bow,pattern as pt
from mathutils.bvhtree import BVHTree
a=args(); pre,out=a[:2]; BB=os.environ.get('BOUND','G:/Firelily_game/model3d/body/火莉莉_素体.blend'); BO=os.environ.get('BOBJ','素体_正式'); AO=os.environ.get('AOBJ','骨架'); L=lambda f:np.load(R+f'tmp/{pre}_{f}.npz',allow_pickle=True)
bpy.ops.wm.open_mainfile(filepath=BB); bo=bpy.data.objects[BO]; ar=bpy.data.objects[AO]; bones=[b.name for b in ar.data.bones]; bi={b:i for i,b in enumerate(bones)}; me=bo.data; NB=len(bones)
BV=np.empty(len(me.vertices)*3); (me.shape_keys.key_blocks[0].data if me.shape_keys else me.vertices).foreach_get('co',BV); BV=BV.reshape(-1,3); BF=[tuple(p.vertices) for p in me.polygons]; gn=[g.name for g in bo.vertex_groups]; BW=np.zeros((len(BV),NB),'f')
for v in me.vertices:
    for g in v.groups:
        if gn[g.group] in bi: BW[v.index,bi[gn[g.group]]]=g.weight
BW/=np.maximum(BW.sum(1),1e-6)[:,None]; KEYS={k.name:(lambda c:(k.data.foreach_get('co',c),c.reshape(-1,3)-BV)[1])(np.empty(len(BV)*3)) for k in (me.shape_keys.key_blocks[1:] if me.shape_keys else ())}
isb=lambda names:np.array([any(b.startswith(n) for n in names) for b in bones]); ARM=isb(['uarm','farm','ftw','hand','th1','th2','th3','ix','md','rg','lt']); HND=isb(['hand','th1','th2','th3','ix','md','rg','lt']); wa=BW[:,ARM].sum(1); wh=BW[:,HND].sum(1); FA=np.array([wa[list(f)].mean() for f in BF]); FH=np.array([wh[list(f)].mean() for f in BF])
def mk(sel): f=[BF[i] for i in np.where(sel)[0]]; return BVHTree.FromPolygons([tuple(p) for p in BV],f),f
TT,TA=mk((FA<.45)),mk((FH<.2))
def near(X,T,Q):
    """X 每点落到身体最近的面上，按重心坐标取 Q（权重或位移）"""
    t,fs=T; O=np.empty((len(X),)+Q.shape[1:],'f')
    for i,x in enumerate(X):
        c,n,k,d=t.find_nearest(Vector(x)); f=list(fs[k]); w=1/(np.linalg.norm(BV[f]-np.array(c),axis=1)+1e-5)**2; w/=w.sum(); O[i]=np.tensordot(w,Q[f],1)
    return O
def lap(E,n,Q,it,hold=None):
    A,B=E.T; dg=np.maximum(np.bincount(A,minlength=n)+np.bincount(B,minlength=n),1); s=Q.shape; q=Q.reshape(n,-1).astype('f').copy(); use=np.where(np.abs(q).max(0)>1e-7)[0]
    for _ in range(it):
        for j in use: q[:,j]=.5*q[:,j]+.5*(np.bincount(A,q[B,j],n)+np.bincount(B,q[A,j],n))/dg
    return q.reshape(s)
def lim(W): 
    k=np.argsort(-W,1)[:,4:]; W=W.copy(); np.put_along_axis(W,k,0,1); W[W<.004]=0; return W/np.maximum(W.sum(1),1e-9)[:,None]
def nrm(P,F): N=np.zeros_like(P); c=np.cross(P[F[:,2]]-P[F[:,0]],P[F[:,3]]-P[F[:,1]]); [np.add.at(N,F[:,i],c) for i in range(4)]; return shade.unit(N)
def outward(P,F,c=(0,-.03)): n=nrm(P,F); return F if (n[:,0]*(P[:,0]-c[0])+n[:,1]*(P[:,1]-c[1])+.3*n[:,2]).sum()>0 else F[:,::-1]
OBJ=[]
def add(name,parts,mats,keys=()):
    """parts：[(P,F,材质序号,W,粗细,SB,PN 或 None,{形变:位移})]，合成一个对象"""
    P=np.concatenate([p[0] for p in parts]); n0=np.r_[0,np.cumsum([len(p[0]) for p in parts])]; F=np.concatenate([p[1]+n for p,n in zip(parts,n0)]); m=bpy.data.meshes.new(name); m.from_pydata(P.tolist(),[],F.tolist()); m.update(); m.polygons.foreach_set('use_smooth',[True]*len(F)); m.polygons.foreach_set('material_index',np.repeat([p[2] for p in parts],[len(p[1]) for p in parts]).astype('i'))
    for k in mats: m.materials.append(bpy.data.materials.get(k) or bpy.data.materials.new(k))
    N=np.concatenate([nrm(p[0],p[1]) for p in parts]); th=np.concatenate([np.broadcast_to(p[4],(len(p[0]),)) for p in parts]); sb=np.concatenate([np.broadcast_to(p[5],(len(p[0]),)) for p in parts]); PN=np.concatenate([p[6] if p[6] is not None else nrm(p[0],p[1]) for p in parts]); W=np.concatenate([lim(p[3]) for p in parts])
    for nm,ty,d in(('_ON','FLOAT_VECTOR',N*th[:,None]),('_PN','FLOAT_VECTOR',PN)): m.attributes.new(nm,ty,'POINT').data.foreach_set('vector',d.astype('f').ravel())
    for nm,d in(('_SB',sb),('_BK',np.ones(len(P)))): m.attributes.new(nm,'FLOAT','POINT').data.foreach_set('value',d.astype('f'))
    o=bpy.data.objects.new(name,m); bpy.context.scene.collection.objects.link(o)
    for j in np.where(W.max(0)>0)[0]:
        g=o.vertex_groups.new(name=bones[j]); 
        for i in np.where(W[:,j]>0)[0]: g.add([int(i)],float(W[i,j]),'REPLACE')
    ks=[k for k in keys if k in KEYS]
    if ks:
        o.shape_key_add(name='基础')
        for k in ks: s=o.shape_key_add(name=k); s.data.foreach_set('co',(P+np.concatenate([p[7].get(k,np.zeros_like(p[0])) for p in parts])).astype('f').ravel()); s.value=0
    x=o.modifiers.new('骨架','ARMATURE'); x.object=ar; OBJ.append((name,len(F),len(ks),int((W>0).sum(1).max()))); return o
KU=[k for k in KEYS if k[:2] in('up','fw')]; KH=[k for k in KEYS if k[:3]=='hip']
def skin(P,F,T,it,keys): E=shade.edges(F); W=lap(E,len(P),near(P,T,BW),it); return W,{k:lap(E,len(P),near(P,T,KEYS[k]),it) for k in keys}
# ---- 上衣
M=L('shirt_m'); P=M['P']; F=outward(P,M['F']); reg=M['reg']; E=shade.edges(F); s=np.abs(reg)>.5; W=np.where(s[:,None],near(P,TA,BW),near(P,TT,BW)); W=lap(E,len(P),W,14); D={k:lap(E,len(P),np.where(s[:,None],near(P,TA,KEYS[k]),near(P,TT,KEYS[k])),14) for k in KU}
PN=shade.shirt_pn(P,F,reg,M['al'],M['A0'],M['AD']); SHT=BVHTree.FromPolygons(P.tolist(),F.tolist())
def onshirt(X):
    """贴在上衣上的东西（影片、领子、胸挡）：直接抄上衣的权重和形变，一起动"""
    Wo=np.zeros((len(X),NB),'f'); Do={k:np.zeros((len(X),3)) for k in D}
    for i,x in enumerate(X): c,n,k,d=SHT.find_nearest(Vector(x)); f=F[k]; w=1/(np.linalg.norm(P[f]-np.array(c),axis=1)+1e-5)**2; w/=w.sum(); Wo[i]=w@W[f]; [Do[q].__setitem__(i,w@D[q][f]) for q in D]
    return Wo,Do
TS=tree(mesh('t',P,F)); BWS=bow.build(lambda x,z:(lambda y:y if y is not None else -.12)(frontsurf(TS)(x,z))); C=L('collar'); CP=C['P']; CF=outward(CP,C['F'])
dp=((shade.smooth(P,E,34)-shade.smooth(P,E,3))*PN).sum(1)*1000; nv,nu=11,17; gw={'翼'+k:BWS['翼'+k][0][:nv*nu].reshape(nv,nu,3) for k in 'LR'}; gt={'飘带'+k:BWS['飘带'+k][0].reshape(17,13,3) for k in 'LR'}
dec=shade.decals(P,F,reg,TS,None,CP[C['I'][:,-1]],{**gw,**gt},dp); bpy.data.objects.remove(bpy.data.objects['t'])
parts=[(P,F,0,W,1.,.5,PN,D)]; K=L('collar_dk'); w,d=onshirt(K['P']); parts.append((K['P'],outward(K['P'],K['F']),0,w,1.,.5,None,d))
for n,(p,f) in dec.items(): w,d=onshirt(p); parts.append((p,f,1,w,0.,0.,None,d))
add('上衣',parts,['shirt','shirtshade'],KU)
# ---- 水手领（蓝线距离存 edge）
w,d=onshirt(CP); w=lap(shade.edges(CF),len(CP),w,6); o=add('水手领',[(CP,CF,0,w,1.,.5,shade.unit(shade.smooth(nrm(CP,CF),shade.edges(CF),20)),d)],['collar'],KU); o.data.attributes.new('edge','FLOAT','POINT').data.foreach_set('value',np.load(R+f'tmp/{pre}_collar_edge.npy').astype('f'))
# ---- 蝴蝶结：结和翼跟 bowK，飘带往下渐渐交给 bow（以后换成实时布料的结果）
parts=[]; one=lambda n:np.eye(NB,dtype='f')[bi[n]]
for n,(p,f) in BWS.items():
    t=np.clip((p[:,2].max()-p[:,2])/np.ptp(p[:,2]),0,1)[:,None] if '飘带' in n else np.zeros((len(p),1)); w=(1-t)*one('bowK')+t*one('bow') if 'bowK' in bi else np.repeat(near(np.array([[0,-.13,bow.KZ]]),TT,BW),len(p),0)
    if '领下' in n: w=onshirt(p)[0]
    parts.append((p,np.array(f),0,w,0. if '翼里' in n else .9,.5-(.25 if ('翼里' in n or '领下' in n) else 0),None,{}))
add('蝴蝶结',parts,['bow'])
# ---- 裙子套装：裙片 + 腰头 + 安全裤，一个对象
S=L('skirt_m'); SP=S['P']; SF=outward(SP,S['F']); n=len(SP)//(sk.NR+1); t=(np.arange(len(SP))//n)/sk.NR; g=np.clip((t-.04)/.5,0,1); g=g*g*(3-2*g); ang=np.degrees(np.arctan2(SP[:,0],-(SP[:,1]+.03)))%360/45; hp=near(SP,TT,BW); w=np.zeros((len(SP),NB),'f')
hip=lap(shade.edges(SF),len(SP),hp,30); base=np.zeros_like(w); base[:,bi['hips']]=1; mixw=(1-.25*g)[:,None]*base+(.25*g)[:,None]*hip
if 'skirt0' in bi:
    k0=np.floor(ang).astype(int)%8; fr=ang-np.floor(ang); 
    for i in range(len(SP)): w[i,bi[f'skirt{k0[i]}']]+=1-fr[i]; w[i,bi[f'skirt{(k0[i]+1)%8}']]+=fr[i]
    w=mixw*(1-g)[:,None]+w*g[:,None]
else: w=mixw
BP,BFc=sk.band(); BFc=outward(BP,BFc); wb=np.zeros((len(BP),NB),'f'); wb[:,bi['hips']]=1; Q=L('safety_m'); QF=outward(Q['P'],Q['F']); qw,qd=skin(Q['P'],QF,TT,8,KH)
add('裙子套装',[(SP,SF,0,w,1.,.5-sk.valley()/1.6,None,{}),(BP,BFc,0,wb,1.,0.,None,{}),(Q['P'],QF,1,qw,1.,.5,None,qd)],['skirt','shorts'],KH)
# ---- 鞋袜
if os.path.exists(feet_file(pre)):
    Z=np.load(feet_file(pre),allow_pickle=True); yb=None
    for sx,sd in((1,'L'),(-1,'R')):
        for grp,nms in(('短袜',[x for x in Z['names'] if '袜' in x]),('皮鞋',[x for x in Z['names'] if '袜' not in x])):
            parts=[]
            for nmx in nms:
                p=Z[nmx+'_P']*(sx,1,1); f=Z[nmx+'_F']; f=f if sx>0 else f[:,::-1]
                if grp=='短袜': w,_=skin(p,f,TT,6,()); w[:, [bi[b] for b in bones if b.startswith('toe')]]=0
                else: 
                    j=np.array(ar.data.bones['toe'+sd].head_local); k=np.clip((j[1]-p[:,1]+.012)/.024,0,1)[:,None] if nmx!='扣' else np.zeros((len(p),1)); w=(1-k)*one('foot'+sd)+k*one('toe'+sd)
                parts.append((p,f,{'mline':1,'buckle':2}.get(dict(zip(Z['names'],Z['mats'])).get(nmx),0),w,0. if nmx.startswith('线') else 1.,.5,None,{}))
            o=add(grp+sd,parts,['sock','mline'] if grp=='短袜' else ['shoe','mline','buckle']); cs=[Z[x+'_C'][:,::sx] if x+'_C' in Z.files else np.ones(Z[x+'_F'].shape+(3,)) for x in nms]; cs=np.concatenate(cs); o.data.color_attributes.new('Col','FLOAT_COLOR','CORNER').data.foreach_set('color',np.concatenate([cs,np.ones(cs.shape[:2]+(1,))],-1).astype('f').ravel())
# 穿脱清单 outfit.json 手工维护，抬高由 shoes2npz.py 写，这里不动它
for o_ in OBJ: print('对象 %s 面 %d 形变 %d 最多骨 %d'%o_)
bpy.ops.wm.save_as_mainfile(filepath=out,copy=True)
