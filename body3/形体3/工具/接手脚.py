# 新手、新脚 → 接到身体上。由 接手脚.sh 调用：-- 身体.blend 手.blend 脚.blend 输出.blend
# 腕口、踝口从身体的走线里自动找（见 找口.py），不看点号
# 手脚按接口整块对位（只平移、转动，不缩放），16 边逐点焊，接口两侧各三圈抓顺；躯干四肢其余部分不动
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,bmesh,numpy as np
from mathutils import Matrix,Vector
from mathutils.kdtree import KDTree
from collections import Counter,defaultdict
手外转=0.0        # 度。手绕前臂轴再转多少，正数＝拇指转向身体内侧
脚外撇=10.5       # 度。脚跟到趾尖的方向相对正前方外撇多少
圈=3; 吸=(1,.72,.38,.12); 权身=(.5,.8,.5,.2); 权件=(.5,.2,.05,0)      # 由接口往外第 0–3 圈：身体吸收差值的份额、身体和手脚各揉多少
HERE=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\','/')+'/'; BODY,SH,JI,OUT=sys.argv[sys.argv.index('--')+1:][:4]
import 找口
def stop(s): print('停：'+s); sys.stdout.flush(); os._exit(3)
def co(me,M=None): a=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',a); a=a.reshape(-1,3); return a if M is None else a@np.array(M)[:3,:3].T+np.array(M)[:3,3]
def openings(F):
    c=Counter(tuple(sorted((a,b))) for f in F for a,b in zip(f,f[1:]+f[:1])); nb=defaultdict(list); [ (nb[a].append(b),nb[b].append(a)) for (a,b),k in c.items() if k==1 ]; seen=set(); L=[]
    for s in nb:
        if s in seen: continue
        l=[s]; seen.add(s)
        while True:
            n=[x for x in nb[l[-1]] if x not in seen]
            if not n: break
            l.append(n[0]); seen.add(n[0])
        L.append(l)
    return L
if not os.path.exists(BODY): stop('找不到 '+BODY)
if os.path.abspath(BODY)==os.path.abspath(OUT): stop('输出不能盖掉身体文件')
bpy.ops.wm.open_mainfile(filepath=BODY); sc=bpy.context.scene; ob=bpy.data.objects.get('头身') or stop('身体文件里没有物体"头身"'); me=ob.data
if 'handL' in ob.vertex_groups or bpy.data.objects.get('手_骨架_L'): stop('这具身体已经接过手脚了，请用没接过的那份')
P0=co(me); F0=[list(p.vertices) for p in me.polygons]; C,nb0=找口.chains(F0,P0)
if len(C)<2 or len(C[1])<8: stop('身体里找不到胳膊和腿的 16 边环串')
臂串,腿串=sorted(C[:2],key=lambda c:-P0[c[-1]][:,2].mean()); 腕序,踝序=臂串[-1],腿串[-1]; 头材={i for i,m in enumerate(me.materials) if m.name.split('.')[0] in('face','ear','mouthin','lash')}; 头点={v for p in me.polygons if p.material_index in 头材 for v in p.vertices}
def beyond(L,prev):
    """环以外、往指尖那边的点（占位手或脚；本来就开口时为空）"""
    s=set(L); st=[x for v in L for x in nb0[v] if x not in s and x not in prev]; out=set(st)
    while st:
        v=st.pop()
        for x in nb0[v]:
            if x not in s and x not in out: out.add(x); st.append(x)
    return out
外手,外脚=beyond(腕序,set(臂串[-2])),beyond(踝序,set(腿串[-2]))
for k,r,q in(('腕口',腕序,外手),('踝口',踝序,外脚)):
    if q&头点: stop(k+'找错了：环外连着头，请看走线')
    print(f'{k} 中心 {tuple(P0[r].mean(0).round(4).tolist())}，环外占位 {len(q)} 点')
# 甲片等和主体不相连的小块：离手脚比离身体近的一起去掉
块=[]; 剩=set(range(len(P0)))
while 剩:
    st=[剩.pop()]; c=set(st)
    while st:
        for x in nb0.get(st.pop(),()):
            if x in 剩: 剩.discard(x); c.add(x); st.append(x)
    块.append(c)
主=max(块,key=len)
for c in 块:
    if c is 主 or c&头点: continue
    m=P0[list(c)].mean(0)
    for q in(外手,外脚):
        if q and np.linalg.norm(P0[list(q)]-m,axis=1).min()<.02: q|=c; break
def part(path,name,line,pick):
    if not os.path.exists(path): stop('找不到 '+path)
    n0=set(bpy.data.collections)
    with bpy.data.libraries.load(path) as (s,t):
        if name not in s.objects: stop(f'{path} 里没有物体"{name}"')
        t.collections=list(s.collections); t.objects=[x for x in s.objects if x in(name,line)]
    objs={o.name.split('.')[0]:o for o in t.objects if o}; o=objs[name]; m=o.data; P=co(m,o.matrix_basis); F=[list(p.vertices) for p in m.polygons]
    if any(len(f)!=4 for f in F): stop(name+' 有不是四边的面')
    R=[l for l in openings(F) if len(l)==16]; R=sorted(R,key=lambda l:pick(P[l].mean(0)))[:1]
    if not R: stop(name+' 没有 16 点的接口')
    at={k:np.array([x.value for x in m.attributes[k].data]) if k in m.attributes else None for k in('_BL','_SB')}; [print(f'  {name} 没有属性 {k}，用 0') for k in at if at[k] is None]
    mat=['nail' if (m.materials[p.material_index].name.startswith('nail')) else 'skin' for p in m.polygons]; G=[g.name for g in o.vertex_groups]; W=[[(G[g.group],g.weight) for g in v.groups] for v in m.vertices]
    col=[c for c in bpy.data.collections if c not in n0]; bones=[]
    for c in col:
        for x in c.objects:
            if x.name.split('.')[0] not in(name,line) and x not in [b[0] for b in bones]: bones.append((x,c.name.split('.')[0]))
    return dict(P=P,F=F,ring=R[0],at=at,mat=mat,W=W,G=G,line=objs.get(line),bones=bones,col=col,obj=o)
def rigid(R,a,b): M=np.eye(4); M[:3,:3]=R; M[:3,3]=np.asarray(b)-R@np.asarray(a); return M     # 先绕 a 转，再把 a 放到 b
ap=lambda M,P:np.asarray(P)@M[:3,:3].T+M[:3,3]
手=part(SH,'手','手_细线',lambda c:c[0]); 脚=part(JI,'脚','脚_细线',lambda c:-c[2])
# 对位
T=P0[腕序].mean(0)-P0[臂串[-9]].mean(0); T/=np.linalg.norm(T); fr=np.array([0,-1,0.])+T*T[1]; fr/=np.linalg.norm(fr); fr=np.array(Matrix.Rotation(np.radians(手外转),3,Vector(T)))@fr; ou=np.cross(T,-fr); R=np.stack([T,-fr,ou],1)      # 手文件：指尖 +X，小指侧 +Y，手背 +Z
手['M']=rigid(R,手['P'][手['ring']].mean(0),P0[腕序].mean(0))
q=脚['P']; y=q[:,1]; h,t=q[y>y.max()-.03].mean(0),q[y<y.min()+.045].mean(0); 现=np.degrees(np.arctan2(t[0]-h[0],h[1]-t[1])); R=np.array(Matrix.Rotation(np.radians(脚外撇-现),3,'Z')); a=q[脚['ring']].mean(0); b=P0[踝序].mean(0); b[2]=a[2]; 脚['M']=rigid(R,a,b)
print(f'脚文件自带外撇 {现:.1f} 度，转成 {脚外撇}')
if abs(P0[踝序][:,2].mean()-q[脚['ring']][:,2].mean())>.015: stop('身体踝口和脚的踝口高度差超过 15 毫米')
# 焊
b=bmesh.new(); b.from_mesh(me); b.verts.ensure_lookup_table(); shp=[b.verts.layers.shape[k] for k in b.verts.layers.shape.keys()]; fl=b.verts.layers.float; dl=b.verts.layers.deform.verify(); b.verts.layers.int.new('src'); b.verts.ensure_lookup_table(); src=b.verts.layers.int['src']; shp=[b.verts.layers.shape[k] for k in b.verts.layers.shape.keys()]; fl=b.verts.layers.float
for v in b.verts: v[src]=v.index
次=len(b.verts); mi={m.name:i for i,m in enumerate(me.materials)}; ring={}
外=外手|外脚; ring['手'],ring['脚']=[b.verts[i] for i in 腕序],[b.verts[i] for i in 踝序]
bmesh.ops.delete(b,geom=[f for f in b.faces if any(v.index in 外 for v in f.verts)],context='FACES_ONLY'); bmesh.ops.delete(b,geom=[v for v in b.verts if v.index in 外],context='VERTS'); info=[]
for k,X in(('手',手),('脚',脚)):
    o=ring[k]
    Q=ap(X['M'],X['P']); r=X['ring']; O=np.array([v.co[:] for v in o]); best=min((np.linalg.norm(O-Q[[r[(s+g*i)%16] for i in range(16)]],axis=1).sum(),s,g) for s in range(16) for g in(1,-1)); _,s,g=best; m={r[(s+g*i)%16]:o[i] for i in range(16)}
    gap=np.linalg.norm(O-Q[[r[(s+g*i)%16] for i in range(16)]],axis=1)*1000; ext=lambda Z:(np.ptp(Z@(fr if k=='手' else np.array([0,1,0])))*1000,np.ptp(Z@(ou if k=='手' else np.array([1,0,0])))*1000); e1,e2=ext(O),ext(Q[r]); print(f'{k}接口 身体 {e1[0]:.1f}×{e1[1]:.1f}  {k} {e2[0]:.1f}×{e2[1]:.1f}  对应点相差 平均{gap.mean():.1f} 最大{gap.max():.1f} 毫米')
    if gap.max()>12: stop(f'{k}的接口和身体差太多，先核对朝向和大小')
    V=[]
    for i,p in enumerate(Q):
        if i in m: v=m[i]; V.append(v); X.setdefault('差',{})[v]=p-np.array(v.co[:]); v.co=p          # 焊点以手脚为准，差值由身体这侧吸收
        else: v=b.verts.new(p); V.append(v); v[src]=次; 次+=1
        for l in shp: v[l]=v.co
        for n in('_BL','_SB'):
            if X['at'][n] is not None: v[fl[n]]=float(X['at'][n][i])
    X['V']=V; X['Q']=Q
    for f,mt in zip(X['F'],X['mat']): q=b.faces.new([V[i] for i in f]); q.material_index=mi[mt]; q.smooth=True
    info.append((k,V,X))
for g in 手['G']: ob.vertex_groups.new(name=g)
gi={g.name:g.index for g in ob.vertex_groups}
for v,w in zip(手['V'],手['W']):
    for n,x in w: v[dl][gi[n]]=x
b.verts.index_update(); b.normal_update(); bad=[e for e in b.edges if len(e.link_faces)==2 and not e.is_contiguous]; bnd=[e for e in b.edges if e.is_boundary and max(abs(v.co.x) for v in e.verts)>1e-5]
if bad: stop(f'接缝处有 {len(bad)} 条边面朝向相反')
# 抓顺：接口上下各三圈，先把两侧的差分摊，再轻揉
rep={}
for k,V,X in info:
    r={X['V'][i] for i in X['ring']}; dist={v:0 for v in r}; fr_=list(r)
    for n in range(1,圈+1):
        nx=[]
        for v in fr_:
            for e in v.link_edges:
                u=e.other_vert(v)
                if u not in dist: dist[u]=n; nx.append(u)
        fr_=nx
    own={v:i for i,v in enumerate(V)}; org={v:np.array(v.co[:]) for v in dist}; 身=[v for v in dist if v not in own]
    kd=KDTree(16); L=list(r); [kd.insert(v.co,i) for i,v in enumerate(L)]; kd.balance(); new={}
    db={v:None for v in r}
    for v,n in dist.items():
        if n==0 or v in own: continue
        c=L[kd.find(v.co)[1]]; v.co=Vector(org[v]+X['差'][c]*吸[n])
    for it in range(8):
        for lam in(.5,-.52):
            new={v:sum((e.other_vert(v).co for e in v.link_edges),Vector())/len(v.link_edges) for v,n in dist.items() if n<=圈}
            for v,c in new.items(): v.co+=(c-v.co)*lam*(权件 if v in own else 权身)[dist[v]]
    for v in dist:
        for l in shp: v[l]=v.co
    a=max(np.linalg.norm(np.array(v.co[:])-X['Q'][own[v]]) for v in dist if v in own)*1000; c=max((np.linalg.norm(np.array(v.co[:])-org[v]) for v in 身),default=0)*1000; print(f'{k} 抓顺：{k}一侧最多动 {a:.2f} 毫米，身体一侧最多 {c:.2f}；其余 {sum(1 for v in V if v not in dist)} 点原样'); X['new']=np.array([v.co[:] for v in V])
nb_=len(bnd); b.verts.ensure_lookup_table(); 序=[v[src] for v in b.verts]
for v,i in zip(b.verts,序): v.index=i
b.verts.sort(); b.verts.index_update(); b.verts.layers.int.remove(b.verts.layers.int['src']); b.to_mesh(me); b.free(); me.update()
# 细线、骨架：左右各一份
for n in [o.name for o in bpy.data.objects if o.name.startswith(('脚_细线_','手_细线_','骨_手块_','骨_足块_'))]: bpy.data.objects.remove(bpy.data.objects[n])
def side(nm,Pw,F,mats,org,c,s,mi=None,hide=False):
    sx=np.array([1 if s=='L' else -1,1,1]); m=bpy.data.meshes.new(nm+'_'+s); og=np.asarray(org)*sx; m.from_pydata((Pw*sx-og).tolist(),[],[list(f) if s=='L' else list(f)[::-1] for f in F]); [m.materials.append(x) for x in mats]; m.polygons.foreach_set('use_smooth',np.ones(len(F),bool))
    if mi is not None: m.polygons.foreach_set('material_index',mi)
    o=bpy.data.objects.new(nm+'_'+s,m); o.location=og; c.objects.link(o); o.hide_render=hide; return o
def newcol(n,par): c=bpy.data.collections.get(n) or bpy.data.collections.new(n); (c.name in par.children) or par.children.link(c); return c
根=bpy.data.collections.get('骨架') or bpy.data.collections.new('骨架'); 根.name in sc.collection.children or 根.name in [c.name for p in bpy.data.collections for c in p.children] or sc.collection.children.link(根); ml=bpy.data.materials.get('mline') or bpy.data.materials.new('mline'); 数=Counter()
for k,V,X in info:
    M=X['M']
    if X['line']:
        l=X['line']; p=ap(M,co(l.data,l.matrix_basis)); kd=KDTree(len(X['Q'])); [kd.insert(c,i) for i,c in enumerate(X['Q'])]; kd.balance(); p=p+np.array([(X['new']-X['Q'])[kd.find(c)[1]] for c in p])   # 细线跟着接口的微调走
        for s in 'LR': side(k+'_细线',p,[tuple(f.vertices) for f in l.data.polygons],[ml],(0,0,0),sc.collection,s)
    else: print(f'{k}文件没有 {k}_细线，跳过')
    for x,cn in X['bones']:
        if x.type=='MESH':
            p=ap(M,co(x.data,x.matrix_basis)); og=ap(M,np.array(x.matrix_basis.translation)[None])[0]; og=p.mean(0) if np.linalg.norm(x.matrix_basis.translation)<1e-6 else og; nm=x.name.split('.')[0]; nm=nm if nm.startswith('骨_') else '骨_'+nm
            for s in 'LR':
                c=newcol(f'骨架_{k}_{s}',根); c=newcol(f'{cn}_{s}',c) if cn!='骨架' else c; side(nm,p,[tuple(f.vertices) for f in x.data.polygons],list(x.data.materials),og,c,s,hide=True); 数[c.name]+=1
        elif x.type=='ARMATURE':
            B=[(q.name,q.parent and q.parent.name,q.use_connect,ap(M,np.array(x.matrix_basis@q.head_local)[None])[0],ap(M,np.array(x.matrix_basis@q.tail_local)[None])[0],M[:3,:3]@np.array((x.matrix_basis.to_3x3()@q.matrix_local.to_3x3())@Vector((0,0,1)))) for q in x.data.bones]
            for s in 'LR':
                sx=np.array([1 if s=='L' else -1,1,1]); nn=lambda n:n[:-1]+s if n and n.endswith('L') else n; c=newcol(f'骨架_{k}_{s}',根); ar=bpy.data.armatures.new(f'{k}_骨架_{s}'); A=bpy.data.objects.new(ar.name,ar); c.objects.link(A); A.hide_render=True; bpy.context.view_layer.objects.active=A; bpy.ops.object.mode_set(mode='EDIT')
                for n,p_,cc,hd,tl,up in B: e=ar.edit_bones.new(nn(n)); e.head=hd*sx; e.tail=tl*sx; e.align_roll(Vector(up*sx))
                for n,p_,cc,*_ in B:
                    if p_: ar.edit_bones[nn(n)].parent=ar.edit_bones[nn(p_)]; ar.edit_bones[nn(n)].use_connect=cc
                bpy.ops.object.mode_set(mode='OBJECT'); 数[A.name]=len(B)
for X in(手,脚):
    for x,_ in X['bones']: bpy.data.objects.remove(x)
    for c in X['col']: bpy.data.collections.remove(c)
    for x in(X['line'],X['obj']):
        if x: bpy.data.objects.remove(x)
# 查
P1=co(me); keep=np.array([i for i in range(len(P0)) if i not in 外]); dv=np.linalg.norm(P1[:len(keep)]-P0[keep],axis=1)*1000; hd=np.isin(keep,list(头点))
print('头和脸动了',dv[hd].max(),'毫米；身体动过的点',int((dv>1e-3).sum()),'/',len(keep),'最多',round(dv.max(),2))
Fn=[tuple(p.vertices) for p in me.polygons]; print('点',len(P1),'面',len(Fn),'全四边',all(len(f)==4 for f in Fn),'中线外的开口边',nb_,'（甲片、口腔本来就开口）'); print('材质',Counter(me.materials[p.material_index].name for p in me.polygons)); print('形变',[k.name for k in me.shape_keys.key_blocks],'属性',[a.name for a in me.attributes if a.name in('_BL','_SB','blush','wb','line')],'最低点',P1[:,2].min().round(4)); print('骨架',dict(数))
bpy.data.orphans_purge(do_recursive=True) if hasattr(bpy.data,'orphans_purge') else None
bpy.ops.wm.save_as_mainfile(filepath=OUT,compress=True); print('存好',OUT)
