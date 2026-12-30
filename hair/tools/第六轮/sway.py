# 摆动检查：按 bones.json 建骨链，直接给每节加旋转，烘成静态网格，做穿插统计。blender -b w.blend --python sway.py
import bpy,sys,os,json,math,numpy as np; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mathutils import Matrix,Vector; from mathutils.bvhtree import BVHTree
J=json.load(open('bones.json',encoding='utf8')); H=[o for o in bpy.data.collections['头发'].objects]
dg=bpy.context.evaluated_depsgraph_get(); hd=bpy.data.objects['头']; bv=BVHTree.FromObject(hd,dg)
ar=bpy.data.armatures.new('hp'); ao=bpy.data.objects.new('hp',ar); bpy.context.scene.collection.objects.link(ao); bpy.context.view_layer.objects.active=ao; bpy.ops.object.mode_set(mode='EDIT')
b=ar.edit_bones.new('head'); b.head=(0,0,1.33); b.tail=(0,0,1.5)
for c,h in J['chains'].items():
    for n in h['nodes']: b=ar.edit_bones.new(n['name']); b.head=n['blender']['head']; b.tail=n['blender']['tail']      # 测试里不设父子，矩阵由下面自己累乘
bpy.ops.object.mode_set(mode='POSE')
for o in H: m=o.modifiers.new('骨','ARMATURE'); m.object=ao
inw=.30                                      # 往头里推的分量只留三成（代替碰撞体）
def field(k,p):
    x,y=p[0],p[1]+.02; r=math.hypot(x,y)+1e-6
    if k=='L': return np.array([y,-x,.03*r])/r                # 头向她左边急转，头发往反方向甩
    if k=='R': return np.array([-y,x,.03*r])/r
    if k=='N': return np.array([0,-1.,0])                      # 低头 28 度，头发顺重力往前垂
    return np.array([-1.,.1,.12])                              # 风从她左侧(+X)吹来
AMP=dict(L=(11,14,17),R=(11,14,17),N=(7,8,8),W=(10,13,16))
def pose(k):
    for c,h in J['chains'].items():
        R=Matrix.Identity(3); pos=Vector(h['nodes'][0]['blender']['head']); soft=(1.45-h['stiffness'])*(1.25 if 'fly' in c else 1)*(.75 if 'bang' in c else 1)
        for j,n in enumerate(h['nodes']):
            a,b_=Vector(n['blender']['head']),Vector(n['blender']['tail']); d=(R@(b_-a)).normalized(); f=field(k,np.array(pos)); nn=np.array([pos.x,pos.y+.02,0]); nn/=np.linalg.norm(nn)+1e-9
            s=f@nn
            if s<0: f=f-nn*s*(1-inw)
            f=Vector(f); mag=min(1,f.length); ax=d.cross(f)
            if ax.length>1e-5:
                ang=min(math.radians(AMP[k][min(j,2)]*soft)*mag,d.angle(f)); R=Matrix.Rotation(ang,3,ax.normalized())@R
            q=np.array(pos+R@(b_-a))                       # 用 bones.json 的头部碰撞球把节点推出去，再重新对准
            for _ in range(3):
                for cc in J['colliders']:
                    b0=cc['blender']; c0=np.array(b0['center']) if 'center' in b0 else None
                    if c0 is None: A0,B0=np.array(b0['a']),np.array(b0['b']); c0=A0+np.clip(((q-A0)@(B0-A0))/((B0-A0)@(B0-A0)),0,1)*(B0-A0)
                    r0=cc['radius']+h['radius']; dv=q-c0; L0=np.linalg.norm(dv)
                    if L0<r0: q=c0+dv/L0*r0
            d1=(R@(b_-a)).normalized(); d2=(Vector(q)-pos).normalized(); R=d1.rotation_difference(d2).to_matrix()@R
            if h.get('max_angle_in') is not None:             # 往脸里只许动一点点
                dn=(R@(b_-a)).normalized(); dr=(b_-a).normalized(); sg=1 if a.x>0 else -1; mx=math.sin(math.radians(h['max_angle_in']))
                if sg*(dr.x-dn.x)>mx: d3=Vector((dr.x-sg*mx,dn.y,dn.z)).normalized(); R=dn.rotation_difference(d3).to_matrix()@R
            dn=(R@(b_-a)).normalized(); dr=(b_-a).normalized(); lim=math.radians(h['max_angle'])*(j+1)/len(h['nodes']); an=dn.angle(dr)      # max_angle 限位
            if an>lim: R=Matrix.Rotation(an-lim,3,dn.cross(dr).normalized())@R
            pb=ao.pose.bones[n['name']]; pb.matrix=Matrix.Translation(pos)@(R@ar.bones[n['name']].matrix_local.to_3x3()).to_4x4(); pos=pos+R@(b_-a)
def inside(p):
    v=0
    for d in ((.13,.21,.97),(.9,-.3,.31),(-.8,.5,.33)):
        d=Vector(d).normalized(); c=0; o=Vector(p)
        for _ in range(20):
            q=bv.ray_cast(o,d)
            if q[0] is None: break
            c+=1; o=q[0]+d*1e-5
        v+=c%2
    return v>=2
def cap(p,c):
    b=c['blender']
    if 'center' in b: return np.linalg.norm(p-np.array(b['center']),axis=1)-c['radius']
    A,B=np.array(b['a']),np.array(b['b']); t=np.clip(((p-A)@(B-A))/((B-A)@(B-A)),0,1); return np.linalg.norm(p-A-t[:,None]*(B-A),axis=1)-c['radius']
rest={o.name:[v.co.copy() for v in o.data.vertices] for o in H}
for k in 'LRNW':
    pose(k); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); out={}
    for o in H: e=o.evaluated_get(dg); out[o.name]=np.array([v.co[:] for v in e.data.vertices])
    bad={}; sh={}; st=0; stn=''; eye=9
    for nm in ('鬓右_短','鬓左_短','鬓右_长','鬓左_长'):
        P=out[nm]; q=P[(P[:,2]>1.383)&(P[:,2]<1.428)&(P[:,1]<-.05)]; eye=min(eye,np.abs(q[:,0]).min() if len(q) else 9)
    for o in H:
        P=out[o.name]; n=[(bv.find_nearest(Vector(p))[0]-Vector(p)).length for p in P if inside(p)]
        if n: bad[o.name]=(len(n),round(max(n)*1000,1))
        dd=min(cap(P,c).min() for c in J['colliders'] if c['bone']!='head')
        if dd<0: sh[o.name]=round(dd*1000,1)
        E=np.array([e.vertices[:] for e in o.data.edges]); Q=np.array([v[:] for v in rest[o.name]]); l0=np.linalg.norm(Q[E[:,0]]-Q[E[:,1]],axis=1); l1=np.linalg.norm(P[E[:,0]]-P[E[:,1]],axis=1); g=l0>.002; r_=(l1[g]/l0[g]).max(); stn=o.name if r_>st else stn; st=max(st,r_)
    print('CHK',k,'穿头',bad,'| 碰颈肩(mm)',sh,'| 边最大拉伸 %.2f'%st,stn,'| 眼高处鬓发离中线最近 %.1f mm（外眼角 94）'%(eye*1000))
    bpy.ops.object.mode_set(mode='OBJECT'); keep={o.name:[x.name for x in o.modifiers] for o in H}
    for o in H:
        for x in o.modifiers: x.show_render=x.show_viewport=False
        o.data.vertices.foreach_set('co',out[o.name].astype(np.float32).ravel()); o.data.update()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('tmp/sway_%s.blend'%k),copy=True)
    for o in H:
        o.data.vertices.foreach_set('co',np.array([v[:] for v in rest[o.name]],np.float32).ravel()); o.data.update()
        for x in o.modifiers: x.show_render=x.show_viewport=True
    bpy.context.view_layer.objects.active=ao; bpy.ops.object.mode_set(mode='POSE')
