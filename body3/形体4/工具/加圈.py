# blender -b --python 加圈.py：起点.blend → tmp/加圈.blend + 工具/起点圈.npz。在躯干、胯、大腿根的横向面带中间各插一圈
import bpy,bmesh,numpy as np,os
H='G:/Firelily_game/model3d/body3/形体4/'
bpy.ops.wm.open_mainfile(filepath=H+'起点.blend'); ob=bpy.data.objects['头身']; me=ob.data; d=np.load(H+'工具/起点.npz'); n0=len(me.vertices)
a=me.attributes.new('tag','INT','POINT'); a.data.foreach_set('value',d['tag'].astype(np.int32))
b=bmesh.new(); b.from_mesh(me); b.edges.ensure_lookup_table()
def strip(e):
    """从一条竖边出发，横着穿过四边面的整条面带"""
    S=[e]; seen={e}
    for f0 in list(e.link_faces):
        f,c=f0,e
        while True:
            o=[x for x in f.edges if not set(x.verts)&set(c.verts)][0]
            if o in seen: break
            seen.add(o); S.append(o); g=[x for x in o.link_faces if x is not f]
            if not g: break
            f,c=g[0],o
    return S
mid=[e for e in b.edges if all(abs(v.co.x)<1e-6 for v in e.verts)]; todo=[]; used=set()
for e in sorted(mid,key=lambda e:-(e.verts[0].co.z+e.verts[1].co.z)):
    m=(e.verts[0].co+e.verts[1].co)/2
    if e in used or not(.74<m.z<1.24): continue
    s=strip(e); used|=set(s); q=np.array([((x.verts[0].co+x.verts[1].co)/2)[:] for x in s]); print('带',len(s),'起',tuple(round(v,3) for v in m),'边长',round(e.calc_length()*1000,1),'z',q[:,2].min().round(3),q[:,2].max().round(3),'x',q[:,0].max().round(3)); todo.append((m,s,q))
pick=[t for t in todo if len(t[1])==17]
# 腿：外侧一列竖边
legs=[e for e in b.edges if e.verts[0].co.z<.80 and .60<(e.verts[0].co.z+e.verts[1].co.z)/2<.80 and abs(e.verts[0].co.z-e.verts[1].co.z)>.02]; pk=[]
for e in legs:
    if e in used: continue
    s=strip(e); used|=set(s); q=np.array([((x.verts[0].co+x.verts[1].co)/2)[:] for x in s]); print('腿带',len(s),'z',q[:,2].min().round(3),q[:,2].max().round(3),'x',q[:,0].min().round(3),q[:,0].max().round(3)); pk.append((e,s,q))
E_=[]
for t in pick: E_+=t[1]
for e,s,q in pk:
    if q[:,2].min()>.60 and len(s)<40: E_+=s
E_=list(dict.fromkeys(E_)); print('插',len(pick),'圈躯干，边',len(E_))
bmesh.ops.subdivide_edges(b,edges=E_,cuts=1,use_grid_fill=True); print('非四边',sum(len(f.verts)!=4 for f in b.faces))
b.to_mesh(me); b.free(); me.update(); P=np.array([v.co[:] for v in me.vertices]); F=np.array([p.vertices[:] for p in me.polygons]) if all(len(p.vertices)==4 for p in me.polygons) else None
t=np.empty(len(P),np.int32); me.attributes['tag'].data.foreach_get('value',t); print(n0,'→',len(P),'旧点没动',np.abs(P[:n0]-d['P']).max(),np.bincount(t),[k.name for k in me.shape_keys.key_blocks])
K=np.array([[v.co[:] for v in k.data] for k in me.shape_keys.key_blocks]); print('基础形变一致',np.abs(K[0]-P).max())
if F is not None:
    me.attributes.remove(me.attributes['tag']); mi=np.array([p.material_index for p in me.polygons]); np.savez(H+'工具/起点圈.npz',P=P,F=F,mi=mi,tag=t,n0=n0); bpy.ops.wm.save_as_mainfile(filepath=H+'工具/加圈.blend',compress=True)
