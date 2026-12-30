# 第二阶段出图：-- 输出前缀 上衣 领 裙 [toon] [save=路径]
import sys; sys.path.insert(0,'G:/Firelily_game/model3d/clothes/tools'); from lib import *; import skirt as sk, bow, toon, shade
a=args(); out,sh,cl,ks=a[:4]; TN='toon' in a; clear()
def orient(o,c=(0,-.03)):
    if sum(p.normal.x*(p.center.x-c[0])+p.normal.y*(p.center.y-c[1])+(p.normal.z*.3) for p in o.data.polygons)<0: o.data.flip_normals()
def paint(o,kind,w=.0011,stripe=False,pn=False,sb=False,calc=False):
    if TN:
        o.data.materials.append(toon.mat(kind,stripe,pn=pn,sb=sb,calc=calc)); sm=[m for m in o.modifiers if m.type=='SOLIDIFY']
        if sm and not kind.startswith('bow'): o.data.materials.append(toon.inner(kind)); sm[0].material_offset=1
        if w: toon.outline(o,w)
b=body((1,2) if os.path.exists(R+f'tmp/{ks.replace("skirt","safety")}_m.npz') else (1,)); paint(b,'skin',.0010); 
for f_,k_ in((('ctx_h1','hair'),('ctx_h2','skin'),('ctx_h3','white')) if TN else (('ctx_hair','hair'),)): h=np.load(R+f'tmp/{f_}.npz'); q_=mesh(f_,h['P'],h['F'],col=(.5,.48,.47,1)); (q_.data.materials.append(toon.flat('亮_'+k_)),toon.outline(q_,.0010)) if TN else None
def put(n,P,F,kind,th=.0012,sub=1,col=(.62,.62,.63,1),w=.0011,stripe=False,off=-1,ori=True,pn=False,sb=False,calc=False):
    o=mesh(n,P,F,col=col)
    if ori: orient(o)
    if sub: m=o.modifiers.new('细分','SUBSURF'); m.levels=m.render_levels=sub; m.boundary_smooth='PRESERVE_CORNERS'
    if th: m=o.modifiers.new('厚度','SOLIDIFY'); m.thickness=th; m.offset=off
    paint(o,kind,w,stripe,pn,sb,calc); return o
M=np.load(R+f'tmp/{sh}_m.npz'); so=mesh('上衣',M['P'],M['F'],col=(.62,.62,.63,1)); orient(so); SF=np.array([p.vertices[:] for p in so.data.polygons])
PN=shade.shirt_pn(M['P'],SF,M['reg'],M['al'],M['A0'],M['AD']); a_=so.data.attributes.new('pn','FLOAT_VECTOR','POINT'); a_.data.foreach_set('vector',PN.astype('f').ravel())
m_=so.modifiers.new('细分','SUBSURF'); m_.levels=m_.render_levels=1; m_.boundary_smooth='PRESERVE_CORNERS'; TS=tree(so); m_=so.modifiers.new('厚度','SOLIDIFY'); m_.thickness=.0012; m_.offset=-1; paint(so,'white',.0011,False,True,False,True)
c=np.load(R+f'tmp/{cl}.npz'); # 领子先细分两档，再逐点量离外缘的距离，蓝线才利落、拐角才方
co=put('水手领',c['P'],c['F'],'white',0,2,w=0,stripe=(8.0,14.2)); t0=np.zeros(c['I'].size); t0[c['I'][:,-1]]=1; at=co.data.attributes.new('t','FLOAT','POINT'); at.data.foreach_set('value',t0.astype('f'))
co.modifiers.active.levels=2; dg=bpy.context.evaluated_depsgraph_get(); ev=co.evaluated_get(dg); me=bpy.data.meshes.new_from_object(ev); co.modifiers.clear(); co.data=me
tv=np.empty(len(me.vertices)); me.attributes['t'].data.foreach_get('value',tv); X=P_of(co,False); be=np.array([e.vertices[:] for e in me.edges if tv[e.vertices[0]]>.999 and tv[e.vertices[1]]>.999]); a_,b_=X[be[:,0]],X[be[:,1]]; ab=b_-a_; ed=np.empty(len(X))
for i in range(len(X)): q=X[i]-a_; w=np.clip((q*ab).sum(1)/((ab*ab).sum(1)+1e-12),0,1); ed[i]=np.linalg.norm(q-ab*w[:,None],axis=1).min()*1000
at=me.attributes.new('edge','FLOAT','POINT'); at.data.foreach_set('value',ed.astype('f'))
m_=co.modifiers.new('厚度','SOLIDIFY'); m_.thickness=.0014; m_.offset=-1
if TN: co.data.materials.append(toon.inner('white')); m_.material_offset=1; toon.outline(co)
d=np.load(R+f'tmp/{cl}_dk.npz'); put('胸挡',d['P'],d['F'],'white',.0008)
k=np.load(R+f'tmp/{ks}_m.npz'); ko=put('裙片',k['P'],k['F'],'white',.0008,1,sb=True); a_=ko.data.attributes.new('sb','FLOAT','POINT'); a_.data.foreach_set('value',sk.valley().astype('f'))
P,F=sk.band(); wb=put('腰头',P,F,'white',0,0)
if TN: wb.data.materials[0]=toon.inner('white')          # 原图 03、04：腰头整条在衣摆的影子里
sf_=R+f'tmp/{ks.replace("skirt","safety")}_m.npz'
if os.path.exists(sf_): q=np.load(sf_); so2=put('安全裤',q['P'],q['F'],'shoe',.0008,1); col_=bpy.data.collections.new('裙子套装（裙片+腰头+安全裤，不可拆）'); bpy.context.scene.collection.children.link(col_); [(col_.objects.link(o_),bpy.context.scene.collection.objects.unlink(o_)) for o_ in (ko,wb,so2)]
bx=(.42,.46,.56,1); T=tree(mesh('t',M['P'],M['F'])); bpy.data.objects.remove(bpy.data.objects['t']); sf=frontsurf(T); hz=lambda x,z:(lambda y:y if y is not None else -.12)(sf(x,z))
BW=bow.build(hz)
for n,(P,F) in BW.items():
    k_='bowin' if ('翼里' in n or '领下' in n) else 'bow'; thin='带' in n
    put('蝴蝶结_'+n,P,F,k_,.0010 if thin else 0,1 if not thin else 1,bx if k_=='bow' else (.34,.38,.48,1),0 if '翼里' in n else .0010,ori=False)
if TN:
    E_=shade.edges(SF); X0=M['P']; dp=((shade.smooth(X0,E_,34)-shade.smooth(X0,E_,3))*PN).sum(1)*1000; ce=c['P'][c['I'][:,-1]]
    nv,nu=11,17; gw={'翼'+k:BW['翼'+k][0][:nv*nu].reshape(nv,nu,3) for k in 'LR'}; gt={'飘带'+k:BW['飘带'+k][0].reshape(17,13,3) for k in 'LR'}
    for n,(P,F) in shade.decals(X0,SF,M['reg'],TS,None,ce,{**gw,**gt},dp).items(): q=mesh('影_'+n,P,F); q.data.materials.append(toon.inner('white'))
for s in a:
    if s.startswith('save='): bpy.ops.wm.save_as_mainfile(filepath=s[5:],copy=True)
(toon.setup if TN else setup)()
if TN: import lib; lib.TOONLIGHT=True; LD.clear(); LD['key']=(-.45,.85,1)
for i,(az,el,cc) in enumerate([(0,0,(0,-.03,.955)),(33,0,(0,-.03,.955)),(90,0,(0,-.03,.955)),(192,0,(0,-.03,.955)),(180,25,(0,-.03,.965))]): cam(az,el,cc,.86,620,860,out=out+f'_{i}.png')
if 'zoom' in a:
    for i,(az,el,cc,h) in enumerate([(0,0,(0,-.1,1.12),.30),(40,0,(0,-.1,1.12),.30),(90,0,(0,-.1,1.12),.30)]): cam(az,el,cc,h,640,640,out=out+f'_z{i}.png')
