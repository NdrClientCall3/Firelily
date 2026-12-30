# 读静止形状（每次重读）：身体半边控制网和 Blender 细分结果、头副本，存 tmp/raw.npz、tmp/head.npz
import bpy,numpy as np,os
H=os.path.dirname(os.path.abspath(__file__)); B=os.path.dirname(H); OD=os.environ.get('FL_OUT',H); os.makedirs(OD+'/tmp',exist_ok=True)
def co(me): x=np.zeros(len(me.vertices)*3); me.vertices.foreach_get('co',x); return x.reshape(-1,3)
def quads(me): return np.array([list(p.vertices)+[-1]*(4-len(p.vertices)) for p in me.polygons])
import glob; _c=[B+'/火莉莉_身体_定稿.blend']+sorted(glob.glob(B+'/形体*/火莉莉_身体_未绑定.blend'),reverse=True); SRC=os.environ.get('FL_SRC',next(f for f in _c if os.path.exists(f))); HEAD=os.environ.get('FL_HEAD',os.path.dirname(B)+'/head2/火莉莉_头.blend')      # 有定稿用定稿，没有就用编号最大的形体
bpy.ops.wm.open_mainfile(filepath=SRC); mn=lambda m:m.name.split('.')[0]; L=[o for o in bpy.data.objects if o.type=='MESH' and any(m and mn(m)=='nail' for m in o.data.materials)]; o=max(L,key=lambda o:len(o.data.vertices)); me=o.data
assert any(m.type=='MIRROR' for m in o.modifiers),'要半边网格加镜像修改器'; assert np.allclose(np.array(o.matrix_world),np.eye(4),atol=1e-6),'物体变换要先应用'
BM=('form','skin','nail'); names=[mn(m) for m in me.materials]; mi=np.array([p.material_index for p in me.polygons]); keep=np.array([names[i] in BM for i in mi]); F=[list(p.vertices) for p,k in zip(me.polygons,keep) if k]; assert all(len(f)==4 for f in F),'要全四边面'      # 头身焊在一起时按材质拆：只留身体的面，脖口那圈点两边各一份
use=np.unique(np.array(F)); mp=np.full(len(me.vertices),-1); mp[use]=np.arange(len(use)); P=co(me)
if me.shape_keys: P=np.array([k.co[:] for k in me.shape_keys.key_blocks[0].data],float)
def at(k,d):
    a=me.attributes.get(k)
    if a is None or a.domain!='POINT' or a.data_type!='FLOAT': return np.full(len(use),d)
    x=np.zeros(len(me.vertices),np.float32); a.data.foreach_get('value',x); return x[use].astype(float)
JT={o.name[3:]:np.array(o.matrix_world.translation[:]) for o in bpy.data.objects if o.name.startswith('关节_')}      # 形体自带的关节中心，有就直接用
np.savez(OD+'/tmp/joints.npz',**JT); print('自带关节',len(JT))
# 手：定稿自带骨架和手指权重（只有左手）
hb=bpy.data.objects.get('手_骨架_L'); HK={}
if hb:
    mw=hb.matrix_world; bs=list(hb.data.bones); g=[x.name for x in o.vertex_groups]; Wh=np.zeros((len(me.vertices),len(bs))); ix={b.name:i for i,b in enumerate(bs)}
    for i,v in enumerate(me.vertices):
        for k in v.groups:
            if g[k.group] in ix: Wh[i,ix[g[k.group]]]=k.weight
    HK=dict(hb=np.array([b.name for b in bs]),hh=np.array([(mw@b.head_local)[:] for b in bs]),ht=np.array([(mw@b.tail_local)[:] for b in bs]),hx=np.array([(mw.to_3x3()@b.matrix_local.to_3x3()).col[0][:] for b in bs]),hz=np.array([(mw.to_3x3()@b.matrix_local.to_3x3()).col[2][:] for b in bs]),hw=Wh[use]); print('手骨架',len(bs))
FT={}                                                             # 脚趾骨：定前掌的弯折线
for q in bpy.data.objects:
    if q.name.endswith('近节_L') and '趾' in q.name: P_=np.array([(q.matrix_world@v.co)[:] for v in q.data.vertices]); FT[q.name[2]]=P_[P_[:,1]>P_[:,1].max()-.004].mean(0)
np.savez(OD+'/tmp/handfoot.npz',**HK,**{'趾'+k:v for k,v in FT.items()})
LN={}
for q in bpy.data.objects:                                       # 细线小件（脚_细线_L/R…）：跟着身体走，不改形状
    if q.type=='MESH' and '细线' in q.name: LN[q.name+'_P']=co(q.data); LN[q.name+'_F']=quads(q.data)
np.savez(OD+'/tmp/lines.npz',**LN)
[os.remove(OD+'/tmp/mat.npy') for _ in(1,) if os.path.exists(OD+'/tmp/mat.npy')]; _c={}
for f in F:
    for e in zip(f,f[1:]+f[:1]): e=tuple(sorted(e)); _c[e]=_c.get(e,0)+1
_nb={}
for (a_,b_),k in _c.items():
    if k==1 and P[a_,2]>1.2 and max(P[a_,0],P[b_,0])>1e-6 and P[b_,2]>1.2: _nb.setdefault(a_,[]).append(b_); _nb.setdefault(b_,[]).append(a_)
rh=np.array([(4*P[v]+sum(P[w] for w in(n if len(n)==2 else [n[0]])) + (P[n[0]]*[-1,1,1] if len(n)==1 else 0))/6 for v,n in _nb.items()])      # 脖口落到细分曲面上的位置
np.savez(OD+'/tmp/raw.npz',ringh=rh,P=P[use],n=np.array(['']*len(use)),F=mp[np.array(F)],mat=np.array([BM.index(names[i]) for i in mi[keep]]),mats=np.array(BM),src=np.array([SRC,o.name]),vid=use,BL=at('_BL',0.),SB=at('_SB',0.))
print('身体',o.name,'半边点',len(use),'面',len(F),SRC,'细线',[k[:-2] for k in LN if k.endswith('_P')],'_SB 范围',at('_SB',0.).min().round(3),at('_SB',0.).max().round(3),'_BL',at('_BL',0.).min().round(3),at('_BL',0.).max().round(3))
bpy.ops.wm.open_mainfile(filepath=HEAD); V=[];F=[];M=[];names=[]; off=0; SB=[]; G=[]
for o in bpy.data.objects:
    if o.type!='MESH' or o.hide_render or '描边' in o.name or '遮片' in o.name or '备份' in o.name: continue
    if o.data.shape_keys:
        for k in o.data.shape_keys.key_blocks[1:]: k.value=0
    for m in o.modifiers:
        if m.type=='SUBSURF': m.levels=min(m.levels,2)
    bpy.context.view_layer.update(); ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; P=co(ev); q=quads(ev)
    mi=np.array([p.material_index for p in ev.polygons]); mn=[m.name for m in o.data.materials]
    for m in mn:
        if m not in names: names.append(m)
    M.append(np.array([names.index(mn[i]) for i in mi])); V.append(P); F.append(np.where(q<0,-1,q+off)); off+=len(P); G.append(np.full(len(P),o.name=='头'))
import sys; sys.path.insert(0,H); from neckshift import pick
HP_=np.concatenate(V); br=np.load(OD+'/tmp/raw.npz')['ringh']; ih=np.concatenate(G); q=HP_[ih]; q=q[(abs(q[:,2]-q[:,2].min())<.0006)]
nm_,fn_,er_=pick(q,br); V=[fn_(HP_)]; print('头的脖子段：',nm_,'脖口差 mm %.2f'%(er_*1e3))
np.savez(OD+'/tmp/head.npz',P=np.concatenate(V),F=np.concatenate(F),mat=np.concatenate(M),mats=np.array(names),ishead=np.concatenate(G)); print('头 点',off)
# 头发：只为出图，跟头走
HA=os.environ.get('FL_HAIR',os.path.dirname(B)+'/hair2/火莉莉_头发.blend'); V=[];F=[];M=[];off=0
if os.path.exists(HA):
    bpy.ops.wm.open_mainfile(filepath=HA)
    for o in bpy.data.objects:
        if o.type!='MESH' or o.hide_render or o.name.split('.')[0].split('_')[0] not in('刘海','后片','头带','头皮','头顶','耳上','里层','飘','鬓'): continue
        for m in list(o.modifiers):
            if m.type=='ARMATURE': o.modifiers.remove(m)
        for m in o.modifiers:
            if m.type=='SUBSURF': m.levels=1
        o.parent=None; bpy.context.view_layer.update(); ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; ev.calc_loop_triangles(); P=co(ev); t=np.array([list(q.vertices)+[-1] for q in ev.loop_triangles]).reshape(-1,4); V.append(P); F.append(np.where(t<0,-1,t+off)); M.append(np.full(len(t),1 if '头带' in o.name else 0)); off+=len(P)
if V: np.savez(OD+'/tmp/hair.npz',P=np.concatenate(V),F=np.concatenate(F),mat=np.concatenate(M)); print('头发 点',off)
