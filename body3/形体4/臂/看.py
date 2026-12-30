import bpy,sys,numpy as np,math
from mathutils import Matrix
a=sys.argv[sys.argv.index('--')+1:]; bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; r=sc.render; r.engine='BLENDER_WORKBENCH'; sc.display.shading.light='STUDIO'; sc.display.shading.color_type='SINGLE'; sc.display.shading.single_color=(.72,.66,.62); sc.display.shading.show_object_outline=True; sc.display.render_aa='8'; sc.view_settings.view_transform='Standard'; w=bpy.data.worlds.new('w'); sc.world=w; w.color=(.8,.8,.8)
cd=bpy.data.cameras.new('c'); cam=bpy.data.objects.new('c',cd); sc.collection.objects.link(cam); sc.camera=cam; cd.type='ORTHO'; k=0
S,W=np.array([.106,.007,1.203]),np.array([.30,-.040,.79]); T=(W-S)/np.linalg.norm(W-S); f0=np.array([0,-1,0.])+T*T[1]; f0/=np.linalg.norm(f0); o0=np.cross(f0,T); o0*=np.sign(o0[0])
for f in a[1:]:
    d=np.load(f); F=d['F']; P=d['P']; keep=((P[F][:,:,0]>.09).any(1))&(P[F][:,:,2].min(1)>.60)&(P[F][:,:,2].max(1)<1.30)&(d['mi'][F[:,0]*0+np.arange(len(F))]>=4); me=bpy.data.meshes.new('m'); me.from_pydata(P.tolist(),[],F[keep].tolist()); me.polygons.foreach_set('use_smooth',np.ones(keep.sum(),bool)); o=bpy.data.objects.new('m',me); sc.collection.objects.link(o); m=o.modifiers.new('s','SUBSURF'); m.levels=m.render_levels=2
    for ang in(0,45,90,180):
        t=math.radians(ang); back=f0*math.cos(t)+o0*math.sin(t); up=-T; right=np.cross(up,back); c=(S+W)/2+T*.045; pos=c+back*3; cam.matrix_world=Matrix([[right[i],up[i],back[i],pos[i]] for i in range(3)]+[[0,0,0,1]]); cd.ortho_scale=.60; r.resolution_x=360; r.resolution_y=1200; r.filepath=a[0]+f'_{k}.png'; k+=1; bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(o)
