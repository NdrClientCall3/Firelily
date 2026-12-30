# 绑定检查：-- 绑定.blend 输出前缀。镜头不低于水平；裙片在网页里走实时布料，这里只看上衣、领子、鞋袜跟得对不对
import sys,json; sys.path.insert(0,'G:/Firelily_game/model3d/clothes/tools'); from lib import *
a=args(); bpy.ops.wm.open_mainfile(filepath=a[0]); ar=bpy.data.objects['骨架']; bo=bpy.data.objects['素体_正式']; COR=json.load(open('G:/Firelily_game/model3d/body/correctives.json',encoding='utf8'))['keys']
for o in bpy.data.objects:
    if o.type=='MESH': o.hide_render=o.name in('素体','膝后线') or False
bo.hide_render=False; me=bo.data; pt=np.array([x.value for x in me.attributes['part'].data]); g=bo.vertex_groups.new(name='隐藏'); g.add(np.where(np.isin(pt,(1,2,8)))[0].tolist(),1,'REPLACE'); 
for m in bo.modifiers:
    m.show_viewport=m.show_render=True
    if m.type=='MASK': m.vertex_group='隐藏'; m.invert_vertex_group=True
for o in bpy.data.objects:
    if o.type=='MESH': o.data.materials.clear(); o.color=(.5,.48,.47,1) if o is bo else (.62,.62,.63,1); [setattr(m,'show_render',True) for m in o.modifiers]
ctx(); setup()
MESH=[o for o in bpy.data.objects if o.type=='MESH' and o.data.shape_keys]
def rot(ax,d): return Matrix.Rotation(math.radians(d),4,ax)
def pose(P):
    for b in ar.pose.bones: b.matrix_basis=Matrix()
    val={}
    for n,R_ in P.items():
        b=ar.pose.bones[n]; r=b.bone.matrix_local.to_3x3(); b.rotation_mode='QUATERNION'; b.rotation_quaternion=(r.inverted()@R_.to_3x3()@r).to_quaternion()
        ax,an=R_.to_quaternion().to_axis_angle(); w=Vector((ax.x,ax.z,-ax.y))*math.degrees(an)            # 网页坐标的轴角
        for k,c in COR.items():
            if c['bone']==n: x=np.array(c['curve']); val[k]=max(val.get(k,0),float(np.interp(w.dot(Vector(c['axis'])),x[:,0],x[:,1])))
    for o in MESH:
        for k in o.data.shape_keys.key_blocks[1:]: k.value=val.get(k.name,0)
    bpy.context.view_layer.update()
Y=(0,1,0); X=(1,0,0); HD=[o for o in bpy.data.objects if o.name.startswith('ctx')]
T={'静止':{},'抬臂90':{'uarmL':rot(Y,-68),'uarmR':rot(Y,68)},'抬臂150':{'clavL':rot(Y,-22),'clavR':rot(Y,22),'uarmL':rot(Y,-106),'uarmR':rot(Y,106)},'前伸90':{'uarmL':rot(X,-82),'uarmR':rot(X,-82)},'弯腰35':{'spine':rot(X,16),'chest':rot(X,19)},'转身40':{'spine':rot((0,0,1),18),'chest':rot((0,0,1),22)}}
i=0
for n,P in T.items():
    pose(P)
    for h in HD: h.hide_render=n not in('静止','抬臂90','抬臂150','前伸90')
    for az in((20,205) if n!='弯腰35' else (75,205)): cam(az,8,(0,-.03,1.08),.62,560,560,out=a[1]+f'{i}.png'); i+=1
