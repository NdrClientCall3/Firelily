# 从成品文件出图：blender -b --python chu.py -- 样式(clay/toon/wire/bone) 输出目录
import bpy,sys,os,math,numpy as np; from mathutils import Matrix,Vector
import sys as _s; _s.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); st,out=sys.argv[sys.argv.index('--')+1:][:2]
bpy.ops.wm.open_mainfile(filepath=R+'/脚.blend'); sc=bpy.context.scene; ob=bpy.data.objects['脚']; ln=bpy.data.objects['脚_细线']; bc=bpy.data.collections['骨架']
T=7.; PH=math.radians(T)
def W(u,s,z): D=(math.sin(PH),-math.cos(PH)); S=(math.cos(PH),math.sin(PH)); k=.001*205/207.5; return Vector((.061435+((u-42)*D[0]+s*S[0])*k,.000483+((u-42)*D[1]+s*S[1])*k,z*k))
def srgb(h): c=[int(h[i:i+2],16)/255 for i in(1,3,5)]; return [x/12.92 if x<.04045 else ((x+.055)/1.055)**2.4 for x in c]+[1]
def toon(nm,hi,lo,bl=None,flat=False):
    m=bpy.data.materials.get(nm) or bpy.data.materials.new(nm); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N=t.nodes.new; L=t.links.new; o=N('ShaderNodeOutputMaterial'); e=N('ShaderNodeEmission'); L(e.outputs[0],o.inputs[0])
    if flat: e.inputs[0].default_value=srgb(hi); return m
    d=N('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value=(1,1,1,1); s=N('ShaderNodeShaderToRGB'); L(d.outputs[0],s.inputs[0])
    def at(a): n=N('ShaderNodeAttribute'); n.attribute_name=a; return n.outputs['Fac']
    def ma(op,a,b):
        n=N('ShaderNodeMath'); n.operation=op
        for i,x in enumerate((a,b)):
            if isinstance(x,(int,float)): n.inputs[i].default_value=x
            else: L(x,n.inputs[i])
        return n.outputs[0]
    v=ma('ADD',s.outputs[0],ma('MULTIPLY',ma('SUBTRACT',at('_SB'),.5),1.5)); r=N('ShaderNodeMapRange'); r.interpolation_type='SMOOTHSTEP'; L(v,r.inputs[0]); r.inputs[1].default_value=.655; r.inputs[2].default_value=.70
    def mix(f,a,b,bt='MIX'):
        x=N('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type=bt; L(f,x.inputs[0]); (L(a,x.inputs[6]) if not isinstance(a,list) else setattr(x.inputs[6],'default_value',a)); x.inputs[7].default_value=b; return x.outputs[2]
    c=mix(r.outputs[0],srgb(lo),srgb(hi))
    if bl: c=mix(ma('MULTIPLY',at('_BL'),.9),c,srgb(bl),'MULTIPLY')
    L(c,e.inputs[0]); return m
def clay(nm,c,rough=.55,spec=.25):
    m=bpy.data.materials.get(nm) or bpy.data.materials.new(nm); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); o=t.nodes.new('ShaderNodeOutputMaterial'); d=t.nodes.new('ShaderNodeBsdfPrincipled'); d.inputs['Base Color'].default_value=(*c,1); d.inputs['Roughness'].default_value=rough; d.inputs['Specular IOR Level'].default_value=spec; t.links.new(d.outputs[0],o.inputs[0]); return m
r=sc.render; r.engine='BLENDER_EEVEE_NEXT'; sc.eevee.taa_render_samples=32; sc.view_settings.view_transform='Standard'; r.image_settings.color_mode='RGB'; sc.eevee.use_fast_gi=True; sc.eevee.use_raytracing=False
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background']
lam=[]
def sun(n,e,a): l=bpy.data.lights.new(n,'SUN'); l.energy=e; l.angle=a; o=bpy.data.objects.new(n,l); sc.collection.objects.link(o); lam.append(o); return o
if st in('clay','wire','bone'):
    clay('skin',(.50,.49,.47)); clay('nail',(.56,.55,.53),.35,.4); clay('bone',(.80,.74,.60)); clay('bone_leg',(.45,.55,.68)); b.inputs[0].default_value=(.46,.46,.47,1); b.inputs[1].default_value=.75; sun('主',2.6,.5); sun('补',.7,1.2); ln.hide_render=True
else:
    toon('skin','#FDEBDD','#F0BBA6','#F4998E'); toon('nail','#FBC9C1','#E59A95'); toon('mline','#C07465','',flat=True); b.inputs[0].default_value=srgb('#CFC9D6'); b.inputs[1].default_value=1; sun('主',math.pi,.0).data.use_shadow=False; sc.eevee.use_fast_gi=False
    # 外壳描边
    m=toon('描边','#8A4A3E','',flat=True); m.use_backface_culling=True; ob.data.materials.append(m); d=ob.modifiers.new('描边','SOLIDIFY'); d.thickness=-.00035; d.offset=-1; d.use_flip_normals=True; d.material_offset=2; d.use_rim=False
if st=='bone':
    bc.hide_render=False; m=clay('skin',(.7,.6,.55)); t=m.node_tree; p=[n for n in t.nodes if n.type=='BSDF_PRINCIPLED'][0]; p.inputs['Alpha'].default_value=.22; m.surface_render_method='BLENDED'; m.use_transparent_shadow=True; ob.data.materials[1]=ob.data.materials[0]
if st=='wire':
    dg=bpy.context.evaluated_depsgraph_get(); clay('线',(.02,.02,.02))
    import cc; me=ob.data; P=np.array([v.co for v in me.vertices]); F=[list(p.vertices) for p in me.polygons]; E={e:[e[0],e[1]] for e in cc.edges_of(F)}; X,G=P,F
    for _ in range(2):
        n=len(X); ek={e:i for i,e in enumerate(cc.edges_of(G))}
        for e,p in E.items():
            q=[p[0]]
            for x,y in zip(p,p[1:]): q+=[n+ek[(min(x,y),max(x,y))],y]
            E[e]=q
        X,G=cc.subdiv(G,X)
    cu=bpy.data.curves.new('l','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.00016
    for p in E.values(): s=cu.splines.new('POLY'); s.points.add(len(p)-1); s.points.foreach_set('co',np.c_[X[p],np.ones(len(p))].ravel())
    cu.materials.append(bpy.data.materials['线']); sc.collection.objects.link(bpy.data.objects.new('l',cu))
V=[('正',0,3,(104,3,50),.112,.112),('内侧',-90,0,(104,0,50),.224,.118),('外侧',90,0,(104,0,50),.224,.118),('后',180,3,(104,3,50),.112,.112),('顶',0,90,(104,4,50),.112,.224),('底',0,-90,(104,4,50),.112,.224),('内前半侧',-42,24,(104,3,42),.180,.146),('外前半侧',40,24,(104,3,42),.180,.146),('外后半侧',135,22,(104,3,42),.180,.146),
   ('趾近_正',0,14,(180,5,12),.092,.058),('趾近_内',-90,0,(172,0,16),.092,.058),('趾近_外前',42,28,(180,5,10),.092,.058)]
if st=='bone': V=V[:3]+[V[4],V[6]]
if st=='wire': V=V[:9]
import sys; sys.path.insert(0,R+'/tools')
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co; cam.type='ORTHO'; cam.clip_start=.01; cam.clip_end=5
os.makedirs(out,exist_ok=True)
for n,y,p,c,wd,ht in V:
    a,e=math.radians(y+T),math.radians(p); bk=Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e))); ri=Vector((math.cos(a),math.sin(a),0)); up=bk.cross(ri); C=W(*c)
    M=Matrix.Identity(4)
    for i in range(3): M[i][0],M[i][1],M[i][2],M[i][3]=ri[i],up[i],bk[i],(C+bk)[i]
    co.matrix_world=M; cam.ortho_scale=max(wd,ht); pp=4800 if n[:2]!='趾近' else 10000; r.resolution_x=round(wd*pp); r.resolution_y=round(ht*pp)
    B=M.to_3x3()
    for l,dv in zip(lam,((-.65,.85,.75),(.9,.1,.55)) if st!='toon' else ((-.62,.95,.42),)): l.rotation_euler=(B@Vector(dv)).to_track_quat('Z','Y').to_euler()
    r.filepath=f'{out}/{st}_{n}.png'; bpy.ops.render.render(write_still=True)
