# Blender 端公用：建网格、相机、渲染法线/AO 通道
import bpy, numpy as np, math
from mathutils import Matrix, Vector
S=0.29/428; ZC=1.295        # 参考图 1 像素 = S 米；下巴底 z=1.295
def to_world(P): P=np.asarray(P,float); return np.stack([P[:,0]*S,-P[:,1]*S,ZC+P[:,2]*S],1)
def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def mesh(name,P,F,mirror=True,sub=2,smooth=True,flip=True):
    me=bpy.data.meshes.new(name)
    # (X,f,Z)->(x,-y,z) 是一次镜像，面要翻一次才朝外
    F=[list(f)[::-1] if flip else list(f) for f in F]
    me.from_pydata(to_world(P).tolist(),[],[list(map(int,f)) for f in F]); me.update()
    ob=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(ob)
    if mirror:
        m=ob.modifiers.new('镜像','MIRROR'); m.use_clip=True; m.merge_threshold=1e-6
    if sub:
        m=ob.modifiers.new('细分','SUBSURF'); m.levels=sub; m.render_levels=sub; m.boundary_smooth='ALL'
    for p in me.polygons: p.use_smooth=smooth
    return ob
def cam_dir(yaw,pitch):
    t,p=math.radians(yaw),math.radians(pitch)
    fwd=np.array([-math.sin(t),-math.cos(t),0.]); back=fwd*math.cos(p)+np.array([0,0,math.sin(p)])
    right=np.array([math.cos(t),-math.sin(t),0.]); up=np.cross(back,right); return right,up,back
def camera(view,w,h,k):
    """view: dict yaw,pitch,scale,u0,v0,box=(x0,y0)；w,h 为参考像素，k 为放大倍数"""
    sc=bpy.context.scene; c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); sc.collection.objects.link(o)
    r,u,b=cam_dir(view['yaw'],view['pitch']); q=math.radians(view.get('roll',0)); r,u=r*math.cos(q)+u*math.sin(q),u*math.cos(q)-r*math.sin(q); c.type='ORTHO'; pix=S/view['scale']
    c.ortho_scale=max(w,h)*pix; c.clip_start=.01; c.clip_end=20
    # 模型原点 (0,0,下巴) 落在参考图 (u0,v0)
    cx=(view['box'][0]+w/2-view['u0'])*pix; cy=-(view['box'][1]+h/2-view['v0'])*pix
    pos=np.array([0,0,ZC])+r*cx+u*cy+b*3
    M=Matrix(((r[0],u[0],b[0],pos[0]),(r[1],u[1],b[1],pos[1]),(r[2],u[2],b[2],pos[2]),(0,0,0,1)))
    o.matrix_world=M; sc.camera=o; sc.render.resolution_x=int(w*k); sc.render.resolution_y=int(h*k); sc.render.resolution_percentage=100
    return o
def setup(samples=24):
    sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=samples; sc.cycles.use_denoising=False; sc.cycles.max_bounces=0
    sc.render.film_transparent=True; sc.cycles.use_adaptive_sampling=False
    try:
        pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type='OPTIX'; pr.get_devices()
        for d in pr.devices: d.use=d.type=='OPTIX'
        sc.cycles.device='GPU'
    except Exception as e: print('CPU',e)
    if not sc.world: sc.world=bpy.data.worlds.new('w')
    sc.world.light_settings.distance=.05
    vl=sc.view_layers[0]; vl.use_pass_normal=True; vl.use_pass_position=True; vl.use_pass_ambient_occlusion=True; vl.use_pass_object_index=True
    sc.render.image_settings.file_format='OPEN_EXR_MULTILAYER'; sc.render.image_settings.color_depth='16'
    sc.view_settings.view_transform='Raw'
def render(path):
    bpy.context.scene.render.filepath=path; bpy.ops.render.render(write_still=True)
