import sys; sys.path.insert(0,'G:/Firelily_game/model3d/body3/tools')
from ops import *
m=M.load('steps/03.json'); g,s=m.grab,m.smooth
for f in m.bm.faces: f.material_index=0
# —— 肩窝补平、三角肌上缘接顺；臀、小腿肚的峰揉开（1500、1515、1452 秒）
g((118,8,1226),(0,0,5),34); s((125,8,1224),46,.5,3); s((122,-26,1200),40,.4,2); s((122,44,1200),40,.4,2)
s((70,86,812),62,.45,2); s((112,40,830),50,.4,2); s((62,58,356),58,.45,2); g((52,56,340),(0,2.5,0),50); s((62,-44,470),26,.3,1)
s((108,0,1110),50,.4,2)
# —— 1421/1473 秒：合并手，桥接。手腕末圈 16 点对手断口 16 点
_c=m.data(); _mat=[f.material_index for f in m.bm.faces]
import subprocess
if not os.environ.get('SHOU_JSON'):                              # 手文件 -> json（另开一个 Blender 读，免得冲掉手里的网格）
    src=os.environ.get('SHOU',R3+'输入/手和脚.blend'); code='''
import bpy,json,sys
bpy.ops.wm.open_mainfile(filepath=%r)
def one(o): me=o.data; A=me.attributes; return {'P':[[c*1000 for c in (o.matrix_world@v.co)] for v in me.vertices],'F':[list(p.vertices) for p in me.polygons],'mat':[int(me.materials[p.material_index].name.startswith('nail')) if me.materials else 0 for p in me.polygons],'BL':[a.value for a in A['_BL'].data] if '_BL' in A else [0]*len(me.vertices),'SB':[a.value for a in A['_SB'].data] if '_SB' in A else [.5]*len(me.vertices)}
json.dump({k:one(bpy.data.objects[k]) for k in ('手','手_细线') if k in bpy.data.objects},open(%r,'w'))
'''%(src,R3+'steps/手.json'); subprocess.run([bpy.app.binary_path,'-b','--factory-startup','--python-exit-code','1','--python-expr',code],check=True,stdout=subprocess.DEVNULL)
SD=json.load(open('steps/手.json')); d=SD['手']; _e={}
for f in d['F']:
    for a,b in zip(f,f[1:]+f[:1]): k=(min(a,b),max(a,b)); _e[k]=_e.get(k,0)+1
_r=sorted({i for e,c in _e.items() if c==1 for i in e}); assert len(_r)==16,f'腕口要 16 点，现在 {len(_r)}'
WR=Vector((571.5,-4.05,1183)); c0=sum((Vector(d['P'][i]) for i in _r),Vector())/16; HO=WR-c0; print('手平移毫米',[round(x,2) for x in HO]); hp=[Vector(p)+HO for p in d['P']]; ring=[hp[i] for i in _r]
B=[v for v in m.bm.verts if v.is_boundary and v.co.x>560]; assert len(B)==16
# 前臂末段按新腕口的宽、厚渐变（肘下 430 起，到腕口满量）
ext=lambda L,k:(max(p[k] for p in L)-min(p[k] for p in L))/2; mid=lambda L,k:(max(p[k] for p in L)+min(p[k] for p in L))/2
bp=[v.co.copy() for v in B]; R_=[(ext(ring,k)/ext(bp,k),mid(bp,k),mid(ring,k)) for k in (1,2)]; print('腕口宽厚比',[round(r[0],3) for r in R_])
for v in m.bm.verts:
    if v.co.x>430:
        t=min(1,(v.co.x-430)/141.5); w=t*t*(3-2*t)
        for k,(r,a,b) in zip((1,2),R_): v.co[k]=v.co[k]+w*((b+(v.co[k]-a)*r)-v.co[k])
nv=[m.bm.verts.new(p) for p in hp]
for v,x,y in zip(nv,d['BL'],d['SB']): v[m.bl]=x; v[m.sb]=y
for f,q in zip(d['F'],d['mat']): m.bm.faces.new([nv[i] for i in f]).material_index=2 if q else 1
hb=[nv[i] for i in _r]; c=sum((v.co for v in hb),Vector())/16; an=lambda v:math.atan2(v.co.z-c.z,v.co.y-c.y)
B.sort(key=an); hb.sort(key=an); k=min(range(16),key=lambda k:sum((B[i].co-hb[(i+k)%16].co).length for i in range(16)))
print('手腕错位',round(max((B[i].co-hb[(i+k)%16].co).length for i in range(16)),2)); bmesh.ops.weld_verts(m.bm,targetmap={B[i]:hb[(i+k)%16] for i in range(16)})
HS=set(v for v in nv if v.is_valid)
for _ in range(5):                                                # 腕上面几圈揉顺，手本身不动
    N={v:sum((e.other_vert(v).co for e in v.link_edges),Vector())/len(v.link_edges) for v in m.bm.verts if v not in HS and v.co.x>490}
    for v,c in N.items(): w=.45*min(1,(v.co.x-490)/70); v.co.y+=(c.y-v.co.y)*w; v.co.z+=(c.z-v.co.z)*w
# —— 肩收窄、放低成溜肩（选肩和胳膊 G，带衰减），颈侧斜方填一点
ss=lambda t:(lambda t:t*t*(3-2*t))(max(0,min(1,t)))
for v in m.bm.verts:
    p=v.co; 
    if p.z<1020: continue
    a=1 if p.x>118 else ss((p.z-1025)/150); w=ss((p.x-30)/78); p.x-=15*w*a; p.z-=6*w*(1 if p.x>105 else ss((p.z-1112)/75))
g((46,8,1250),(3,0,3),26); g((30,28,1254),(0,2,3),24)
s((60,6,1246),34,.5,3); s((70,-20,1238),30,.4,2); s((352,8,1150),42,.45,3); s((330,12,1156),30,.4,1); s((345,10,1205),34,.4,1)
g((60,60,300),(0,3,0),50); s((62,58,350),60,.4,2)
m.save('steps/04T.json')
# —— 1588-1594 秒：选胳膊，R 转下来；肩头带衰减
piv=Vector((90,8,1194)); ang=math.radians(62)
for v in m.bm.verts:
    p=v.co
    if p.x<56 or p.z<1098: continue
    t=(p.x-(70+max(0,(1194-p.z))*.10))/70; t=max(0,min(1,t)); w=t*t*(3-2*t)
    if w<=0: continue
    a=ang*w; q=p-piv; v.co=piv+Vector((q.x*math.cos(a)+q.z*math.sin(a),q.y,-q.x*math.sin(a)+q.z*math.cos(a)))
E0=piv+Vector((math.cos(ang)*241,0,-math.sin(ang)*241)); ax=Vector((math.cos(ang),0,-math.sin(ang)))      # 肘
up=Vector((math.sin(ang),0,math.cos(ang)))
for v in m.bm.verts:                                                         # 肘微弯
    t=((v.co-E0).dot(ax)+22)/44
    if v.co.x<150 or t<=0: continue
    t=min(1,t); w=t*t*(3-2*t); v.co=E0+Vector((0,6,0))+Matrix.Rotation(math.radians(-9)*w,3,up)@(v.co-E0-Vector((0,6,0)))
# —— 手的细线跟着同样的姿势走
if '手_细线' in SD:
    X=SD['手_细线']; Q=[]
    for p in X['P']:
        q=Vector(p)+HO+Vector((-15,0,-6))-piv; q=piv+Vector((q.x*math.cos(ang)+q.z*math.sin(ang),q.y,-q.x*math.sin(ang)+q.z*math.cos(ang))); o_=E0+Vector((0,6,0)); Q.append(list(o_+Matrix.Rotation(math.radians(-9),3,up)@(q-o_)))
    json.dump({'P':Q,'F':X['F']},open('steps/手线.json','w'))
elif os.path.exists('steps/手线.json'): os.remove('steps/手线.json')
print(m.check()); m.save('steps/04.json')
