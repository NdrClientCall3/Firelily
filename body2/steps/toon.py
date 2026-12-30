# 近景卡通图：两色加描边，八个方向同 手.jpg
import sys; sys.path.insert(0,'G:/Firelily_game/model3d/body2/steps'); from hand import *
src=sys.argv[sys.argv.index('--')+1]; d=np.load(TMP+src+'_手.npz',allow_pickle=True); X=d['P'].astype(float); G=[list(map(int,f)) for f in d['F']]; mi=[int(m) for m in d['m']]; nm=[str(n) for n in d['n']]
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
ed=[e for e in cc.edges_of(G)]; E=cc.edges_of(G); NB=[e for e,f in E.items() if len(f)==2 and {mi[f[0]],mi[f[1]]}=={0,2}]; NB+=[e for e in E if nm[e[0]][1:3]=='eT' and nm[e[1]][1:3]=='eT']
wp={e:[e[0],e[1]] for e in E}
for _ in range(2):
    n=len(X); ek={e:j for j,e in enumerate(cc.edges_of(G))}
    for e,p in wp.items():
        q=[p[0]]
        for x,y in zip(p,p[1:]): q+=[n+ek[(min(x,y),max(x,y))],y]
        wp[e]=q
    mi=[m for m in mi for _i in range(4)]; X,G=cc.subdiv(G,X)
def lin(h): c=[int(h[i:i+2],16)/255 for i in(0,2,4)]; return [q/12.92 if q<.04045 else ((q+.055)/1.055)**2.4 for q in c]+[1]
def toon(n,a,c):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); D=t.nodes.new('ShaderNodeBsdfDiffuse'); s=t.nodes.new('ShaderNodeShaderToRGB'); r=t.nodes.new('ShaderNodeValToRGB'); e=t.nodes.new('ShaderNodeEmission'); o=t.nodes.new('ShaderNodeOutputMaterial'); D.inputs[0].default_value=(1,1,1,1); r.color_ramp.elements[0].position=.40; r.color_ramp.elements[0].color=lin(c); r.color_ramp.elements[1].position=.43; r.color_ramp.elements[1].color=lin(a)
    t.links.new(D.outputs[0],s.inputs[0]); t.links.new(s.outputs[0],r.inputs[0]); t.links.new(r.outputs[0],e.inputs[0]); t.links.new(e.outputs[0],o.inputs[0]); return m
def flat(n,c,cull=False):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); e=t.nodes.new('ShaderNodeEmission'); o=t.nodes.new('ShaderNodeOutputMaterial'); e.inputs[0].default_value=lin(c); t.links.new(e.outputs[0],o.inputs[0]); m.use_backface_culling=cull; return m
SK,NL,LN,LK=toon('skin','FCE6D6','EFB6A2'),toon('nail','FFD3CB','E99C92'),flat('线','6B3F33',True),flat('线2','A9604F'); WR=flat('线3','5A5A60'); obs={}
P=np.c_[X[:,1],-(X[:,2]-1.183),X[:,0]-.568]                                        # 指尖朝上、手背朝镜头：这样映射正好是她的右手
for hand in 'RL':
    Q=P*([1,1,1] if hand=='R' else [-1,1,1]); F=[f if hand=='R' else f[::-1] for f in G]
    q=Q[np.array(F)]; vol=np.einsum('ij,ij->i',q[:,0],np.cross(q[:,1],q[:,2])).sum(); F=F if vol>0 else [f[::-1] for f in F]
    me=bpy.data.meshes.new(hand); me.from_pydata(Q.tolist(),[],[list(map(int,f)) for f in F]); [me.materials.append(m) for m in(SK,SK,NL,LN)]; me.polygons.foreach_set('material_index',np.array(mi,np.int32)); me.polygons.foreach_set('use_smooth',np.ones(len(F),bool)); o=bpy.data.objects.new(hand,me); sc.collection.objects.link(o)
    s=o.modifiers.new('边','SOLIDIFY'); s.thickness=.00055; s.offset=1; s.use_flip_normals=True; s.use_rim=False; s.material_offset=3; s.material_offset_rim=3; L=[o]
    def curve(paths,w,m,push): 
        cu=bpy.data.curves.new('c','CURVE'); cu.dimensions='3D'; cu.bevel_depth=w
        for p in paths: k=cu.splines.new('POLY'); k.points.add(len(p)-1); k.points.foreach_set('co',np.c_[Q[p],np.ones(len(p))].ravel())
        cu.materials.append(m); c=bpy.data.objects.new('c',cu); sc.collection.objects.link(c); return c
    L.append(curve([wp[e] for e in NB],.00017,LK,0)); w=curve(list(wp.values()),.00010,WR,0); obs[hand]=(L,w)
r=sc.render; r.engine='BLENDER_EEVEE_NEXT'; r.film_transparent=False; sc.world=bpy.data.worlds.new('w'); sc.world.use_nodes=True; sc.world.node_tree.nodes['Background'].inputs[0].default_value=lin('B9BEC2'); sc.world.node_tree.nodes['Background'].inputs[1].default_value=1; sc.view_settings.view_transform='Standard'; r.image_settings.file_format='PNG'; sc.eevee.taa_render_samples=32
# 世界光会影响漫反射：给材质单独用灯，世界只当背景
nt=sc.world.node_tree; lp=nt.nodes.new('ShaderNodeLightPath'); mx=nt.nodes.new('ShaderNodeMixShader'); bk=nt.nodes.new('ShaderNodeBackground'); bk.inputs[0].default_value=(.12,.12,.12,1); nt.links.new(lp.outputs[0],mx.inputs[0]); nt.links.new(bk.outputs[0],mx.inputs[1]); nt.links.new(nt.nodes['Background'].outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],nt.nodes['World Output'].inputs[0])
sun=bpy.data.objects.new('sun',bpy.data.lights.new('sun','SUN')); sun.data.energy=2.6; sun.data.angle=0; sun.data.use_shadow=False; sc.collection.objects.link(sun)
V=[('R',0,0,0),('R',180,0,0),('L',90,0,0),('L',-90,0,0),('L',180,112,0),('R',28,8,0),('L',152,8,0),('R',0,0,1)]
for i,(hd,yaw,pit,wire) in enumerate(V):
    for k,(L,w) in obs.items():
        for o in L: o.hide_render=k!=hd
        w.hide_render=not(k==hd and wire)
    t,p=math.radians(yaw),math.radians(pit); back=np.array([math.sin(t)*math.cos(p),-math.cos(t)*math.cos(p),math.sin(p)]); right=np.array([math.cos(t),math.sin(t),0]); up=np.cross(back,right)
    a=(Q:=P*([1,1,1] if hd=='R' else [-1,1,1])); u=a@right; v=a@up; ce=right*(u.min()+u.max())/2+up*(v.min()+v.max())/2; c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); sc.collection.objects.link(o); c.type='ORTHO'; c.ortho_scale=.150; c.clip_start=.01; pos=ce+back*1; o.matrix_world=Matrix([[right[j],up[j],back[j],pos[j]] for j in range(3)]+[[0,0,0,1]]); sc.camera=o
    l=back*.55-right*.50+up*.62
    if i in(1,6): l=back*.52+right*(.75 if i==1 else -.75)+up*.40                                   # 掌心两张从拇指侧打光，看得出凹凸
    sun.matrix_world=Vector(l).to_track_quat('Z','Y').to_matrix().to_4x4(); r.resolution_x=700; r.resolution_y=760; r.filepath=TMP+'toon_%s_%d.png'%(src,i); bpy.ops.render.render(write_still=True)
