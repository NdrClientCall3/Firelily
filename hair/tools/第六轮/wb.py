# 工作台快速渲染：灰模 / 分色 / 线框；blender -b x.blend --python wb.py -- 模式 前缀 视角,.. 倍数
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,math,numpy as np; from mathutils import Matrix
import bl,hv
def hide_extra(noeye=False):
    for o in bpy.data.objects:
        if o.name.startswith(('描边壳','低面','远眼','双眼皮x')): o.hide_render=True
def cam(v,k):
    c=hv.get(v); w,h=c['wh']
    for o in [o for o in bpy.data.objects if o.type=='CAMERA']: bpy.data.objects.remove(o)
    return bl.camera(c,w,h,k)
def setup(mode,bg=.66):
    sc=bpy.context.scene; sc.render.engine='BLENDER_WORKBENCH'; sc.render.film_transparent=False
    sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_depth='8'; sc.view_settings.view_transform='Standard'
    sh=sc.display.shading; sc.display.render_aa='8'
    sh.light='STUDIO'; sh.show_object_outline=mode=='split'; sh.object_outline_color=(.05,.05,.05)
    sh.show_cavity=mode!='wire'; sh.cavity_type='BOTH'; sh.cavity_ridge_factor=.6; sh.cavity_valley_factor=1.; sh.curvature_ridge_factor=.6; sh.curvature_valley_factor=1.
    sh.show_shadows=False; sh.show_specular_highlight=mode=='gray'
    sh.color_type={'gray':'SINGLE','split':'OBJECT','wire':'SINGLE'}[mode]; sh.single_color=(.8,.8,.8)
    sh.show_backface_culling=False
    sh.background_type='VIEWPORT'; b=((bg+.055)/1.055)**2.4; sh.background_color=(b,b,b)
    if not sc.world: sc.world=bpy.data.worlds.new('w')
    sc.world.use_nodes=False; sc.world.color=(b,b,b)
def render(v,k,path): cam(v,k); bpy.context.scene.render.filepath=os.path.abspath(path); bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    a=sys.argv[sys.argv.index('--')+1:]; mode,pre,vs,k=a[0],a[1],a[2],float(a[3]); hide_extra(); setup(mode)
    if mode=='wire':
        H=list(bpy.data.collections['头发'].objects); bpy.context.scene.display.shading.color_type='MATERIAL'
        for m in bpy.data.materials: m.diffuse_color=(.55,.55,.55,1)
        k0=bpy.data.materials.new('线框'); k0.diffuse_color=(.01,.01,.02,1); bpy.context.scene.display.shading.show_cavity=False
        for o in H:
            cu=bpy.data.curves.new('w','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.00022; cu.bevel_resolution=0; cu.materials.append(k0); V=[v.co for v in o.data.vertices]
            for e in o.data.edges: q=cu.splines.new('POLY'); q.points.add(1); q.points[0].co=(*V[e.vertices[0]],1); q.points[1].co=(*V[e.vertices[1]],1)
            bpy.context.scene.collection.objects.link(bpy.data.objects.new('w',cu))
    for v in vs.split(','): render(v,k,pre+'_'+v+'.png')
