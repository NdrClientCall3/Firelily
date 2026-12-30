import sys; sys.path.insert(0,'G:/Firelily_game/model3d/body3/tools')
from ops import *
# —— 重新读脚（每次都读最新的）
bpy.ops.wm.open_mainfile(filepath=os.environ.get('JIAO',R3+'脚/脚.blend')); o=bpy.data.objects['脚']; me=o.data
fp=[Vector(v.co)*1000 for v in me.vertices]; ff=[list(p.vertices) for p in me.polygons]; fm=[int(me.materials[p.material_index].name.startswith('nail')) for p in me.polygons]; bl,sb=[[a.value for a in me.attributes[k].data] if k in me.attributes else [d0]*len(fp) for k,d0 in (('_BL',0),('_SB',.5))]
_e={}
for f in ff:
    for a,b in zip(f,f[1:]+f[:1]): _e[tuple(sorted((a,b)))]=_e.get(tuple(sorted((a,b))),0)+1
_r={i for e,c in _e.items() if c==1 for i in e}; assert len(_r)==16,f'踝口要 16 点，现在 {len(_r)}'
OFF=Vector((65,20,100))-sum((fp[i] for i in _r),Vector())/16; print('脚平移毫米',[round(x,2) for x in OFF]); json.dump({'OFF':list(OFF)},open('steps/脚平移.json','w'))
m=M.load('steps/05.json'); bm=m.bm; g,s=m.grab,m.smooth
TOP={v:v.co.copy() for v in bm.verts if v.is_boundary and v.co.z>1265}
# —— 肘窝、膝窝、膝盖
el=Vector((90+241*math.cos(math.radians(62)),4,1194-241*math.sin(math.radians(62)))); s(el+Vector((0,-24,-4)),40,.5,4); s(el+Vector((-22,0,-34)),36,.4,2)
s((62,40,455),44,.4,2); s((62,-42,452),26,.35,1); g((62,-47,470),(0,-2,0),18); g((44,-38,470),(1,2,0),16); g((80,-38,470),(-1,2,0),16); g((62,-42,440),(0,1.5,0),14); g((62,-60,560),(0,-1.5,0),60)
g((62,-32,300),(0,-2,0),70)
# —— 锁骨、胸骨窝（补充视频 741 秒；原图 02 领口能看到）
for p in ((24,-52,1232),(42,-45,1233),(60,-34,1234),(76,-18,1234)): g(p,(0,-3,1.6),17)
for p in ((40,-26,1249),(58,-14,1246)): g(p,(0,3,-3.2),17)
g((0,-49,1238),(0,2.5,-1),14)
s((60,40,1238),30,.3,1); g((40,8,1250),(2,0,4),24); s((44,10,1248),26,.35,2)
for v,c in TOP.items(): v.co=c
# —— 接脚：脚整体平移，踝口 16 对 16 合并
B=[v for v in bm.verts if v.is_boundary and v.co.z<130]; assert len(B)==16,len(B)
nv=[bm.verts.new(p+OFF) for p in fp]
for v,a,b in zip(nv,bl,sb): v[m.bl]=a; v[m.sb]=b
for f,q in zip(ff,fm): bm.faces.new([nv[i] for i in f]).material_index=2 if q==1 else 1
hb=[v for v in nv if v.is_boundary]; c=sum((v.co for v in hb),Vector())/16; an=lambda v:math.atan2(v.co.y-c.y,v.co.x-c.x); B.sort(key=an); hb.sort(key=an)
k=min(range(16),key=lambda k:sum((B[i].co-hb[(i+k)%16].co).length for i in range(16))); print('踝口错位',round(max((B[i].co-hb[(i+k)%16].co).length for i in range(16)),2))
ks=set(nv); bmesh.ops.weld_verts(bm,targetmap={B[i]:hb[(i+k)%16] for i in range(16)}); ks={v for v in nv if v.is_valid}
for _ in range(4):                                                    # 踝上面几圈揉顺，脚不动
    N={v:sum((e.other_vert(v).co for e in v.link_edges),Vector())/len(v.link_edges) for v in bm.verts if v not in ks and 100<v.co.z<210 and v.co.x<140}
    for v,c in N.items(): w=.45*(1-(v.co.z-100)/110); v.co.x+=(c.x-v.co.x)*w; v.co.y+=(c.y-v.co.y)*w
# —— 材质：0 form 躯干布面，1 skin，2 nail
for f in bm.faces:
    if f.material_index: continue
    c=f.calc_center_median(); r=c-Vector((90,8,1194)); D=Vector((math.cos(math.radians(62)),0,-math.sin(math.radians(62)))); t=r.dot(D); d=(r-D*t).length
    neck=c.z>1246-(.18*(c.x) if c.y<0 else 0) and c.x<50 or (c.y<-20 and c.z>1190 and c.x<44); arm=t>62 and d<60 and c.x>98; leg=c.z<655
    f.material_index=1 if neck or arm or leg else 0
bm.normal_update(); print(m.check(),'边界',sum(e.is_boundary for e in bm.edges),'(中线',sum(e.is_boundary and abs(e.verts[0].co.x)+abs(e.verts[1].co.x)<1e-3 for e in bm.edges),')'); m.save('steps/06.json')
