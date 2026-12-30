# 代用衣服真的当布算一遍：以身体为碰撞体往下搭。姿势时身体从标准姿势逐步摆过去，布跟着
import bpy,numpy as np,time
from mathutils import Matrix
def obj(nm,P,F,m=None):
    me=bpy.data.meshes.new(nm); me.from_pydata(P.tolist(),[],F if isinstance(F,list) else F.tolist()); me.polygons.foreach_set('use_smooth',np.ones(len(F),bool)); o=bpy.data.objects.new(nm,me); bpy.context.scene.collection.objects.link(o)
    if m: me.materials.append(m)
    return o
def anim(o,Ps,f0,f1):
    """按顺序的几个形状做成绝对形变动画"""
    if len(Ps)<2: return
    for i,p in enumerate(Ps): k=o.shape_key_add(name=f'k{i}'); k.data.foreach_set('co',p.ravel()); k.interpolation='KEY_LINEAR'
    s=o.data.shape_keys; s.use_relative=False; [s.key_blocks[i] for i in range(len(Ps))]; fr=[k.frame for k in s.key_blocks]
    s.eval_time=fr[0]; s.keyframe_insert('eval_time',frame=f0); s.eval_time=fr[-1]; s.keyframe_insert('eval_time',frame=f1)
    for c in s.animation_data.action.fcurves:
        for k in c.keyframe_points: k.interpolation='LINEAR'
def collide(o,out=.0025):
    m=o.modifiers.new('碰','COLLISION'); o.collision.thickness_outer=out; o.collision.thickness_inner=.02; o.collision.cloth_friction=8; o.collision.damping=.6; o.collision.use_culling=True
def sim(nm,Ps,F,pin,cols,mat,f1,f2,bend=.12,ease=0.,q=7,mass=.16,goal=.18):
    """Ps 布的形状序列（首个是初始形状），pin 0..1；返回最后一帧的点"""
    sc=bpy.context.scene; o=obj(nm,Ps[0],F,mat); anim(o,Ps,4,f1); g=o.vertex_groups.new(name='钉')
    pin=np.maximum(pin,goal)      # 整件都轻轻拉向跟着身体转过去的位置，免得缩上去
    for v in range(len(pin)): g.add([v],float(pin[v]),'REPLACE')
    m=o.modifiers.new('布','CLOTH'); s=m.settings; s.quality=q; s.mass=mass; s.tension_stiffness=s.compression_stiffness=12; s.shear_stiffness=4; s.bending_stiffness=bend; s.tension_damping=s.compression_damping=s.shear_damping=8; s.bending_damping=.6; s.air_damping=2.5; s.shrink_min=-ease; s.vertex_group_mass='钉'; s.pin_stiffness=9
    s.effector_weights.gravity=.35; c=m.collision_settings; c.collision_quality=3; c.distance_min=.0025; c.use_self_collision=False; m.point_cache.frame_start=1; m.point_cache.frame_end=f2; sc.frame_start=1; sc.frame_end=f2; t=time.time()
    for f in range(1,f2+1): sc.frame_set(f)
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); n=len(o.data.vertices); a=np.empty(n*3); e.data.vertices.foreach_get('co',a); bpy.data.objects.remove(o); print(nm,n,'点',round(time.time()-t,1),'秒'); return a.reshape(-1,3)

def calm(q,f,P,F,gap,n=20,凳=None,外=None,贴=None):
    """把碎褶揉掉，只留大的垂势；揉完保证不穿身体（也不穿里面的裤子、凳面）"""
    from mathutils.bvhtree import BVHTree; import 代衣 as C
    c={}; [c.__setitem__((min(a,b),max(a,b)),c.get((min(a,b),max(a,b)),0)+1) for g in f for a,b in zip(g,list(g[1:])+[g[0]])]; bd=np.unique([e for e,k in c.items() if k==1]); T=[(BVHTree.FromPolygons(P.tolist(),F.tolist()),gap)]
    if 外: T.append((BVHTree.FromPolygons(外[0].tolist(),[list(map(int,g)) for g in 外[1]]),.0035))
    f=f if isinstance(f,list) else f.tolist(); f=[list(map(int,g)) for g in f]
    for r in range(4):
        q=C.smooth(q,f,n//4,.5,bd) if len(bd) else C.smooth(q,f,n//4,.5)
        for t,g in T:
            for i in range(len(q)):
                p,nn,_,ds=t.find_nearest(q[i])
                if p is None or ds>.03: continue
                h=(q[i][0]-p[0])*nn[0]+(q[i][1]-p[1])*nn[1]+(q[i][2]-p[2])*nn[2]
                if h<g: q[i]+=np.array(nn)*(g-h)
                elif 贴 and h>贴: q[i]-=np.array(nn)*(h-贴)      # 坐下时裤腿搭在大腿上，不张着口
        if 凳 is not None: m=(q[:,1]>.12)&(np.abs(q[:,0])<.2)&(q[:,2]<凳+.0008)&(q[:,2]>凳-.04); q[m,2]=凳+.0008
    return q
