import sys; sys.path.insert(0,'G:/Firelily_game/model3d/body2/steps'); from withhead import *
bpy.ops.wm.open_mainfile(filepath=MD+'body2/火莉莉_身体_未绑定.blend'); sc=bpy.context.scene; B=bpy.data.objects['身体']; L=load(True); B.hide_render=False; sc.render.film_transparent=False
lin=lambda h:[(lambda q:q/12.92 if q<.04045 else ((q+.055)/1.055)**2.4)(int(h[i:i+2],16)/255) for i in(0,2,4)]+[1]
def mat(m,a,c=None):
    m.use_nodes=True; t=m.node_tree; t.nodes.clear(); e=t.nodes.new('ShaderNodeEmission'); o=t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(e.outputs[0],o.inputs[0]); e.inputs[0].default_value=lin(a); m.blend_method='HASHED' if hasattr(m,'blend_method') else m.blend_method
    if c:
        D=t.nodes.new('ShaderNodeBsdfDiffuse'); s=t.nodes.new('ShaderNodeShaderToRGB'); r=t.nodes.new('ShaderNodeValToRGB'); D.inputs[0].default_value=(1,1,1,1); r.color_ramp.elements[0].position=.40; r.color_ramp.elements[1].position=.43; r.color_ramp.elements[0].color=lin(c); r.color_ramp.elements[1].color=lin(a); t.links.new(D.outputs[0],s.inputs[0]); t.links.new(s.outputs[0],r.inputs[0]); t.links.new(r.outputs[0],e.inputs[0])
C={'form':('F2F1EE','C6CAD6'),'skin':('FCE6D6','EFB6A2'),'face':('FCE6D6','EFB6A2'),'ear':('FCE6D6','EFB6A2'),'skull':('FCE6D6','EFB6A2'),'nail':('FFD3CB','E99C92'),'hair':('EFCF97','C99E6D'),'band':('FAFAF8','C6CEE4'),'white':('F8F8F6',),'lidshade':('C9CEDC',),'iris':('5C8FC4',),'spark':('FFFFFF',),'star':('FFFFFF',),'lash':('3A2A28',),'crease':('8A5A48',),'brow':('8A6440',),'mline':('8A4B3E',),'mouthin':('B4584E',),'noseside':('EFB6A2',)}
for m in bpy.data.materials: mat(m,*C.get(m.name.split('.')[0],('EFCF97','C99E6D')))
ln=bpy.data.materials.new('外线'); mat(ln,'6B3F33'); ln.use_backface_culling=True
def edge(o,w):
    o.data.materials.append(ln); n=len(o.data.materials)-1; s=o.modifiers.new('外线','SOLIDIFY'); s.thickness=w; s.offset=1; s.use_flip_normals=True; s.use_rim=False; s.material_offset=n; s.material_offset_rim=n; return s
S=[edge(B,.0016)]+[edge(o,.0014) for o in L if o.name.split('_')[1].split('.')[0] in('头','头带') or any(o.name[5:].startswith(k) for k in('鬓','后','刘海','短发','碎'))]
r=sc.render; r.engine='BLENDER_EEVEE_NEXT'; r.image_settings.file_format='PNG'; sc.view_settings.view_transform='Standard'; sc.eevee.taa_render_samples=24
w=sc.world=bpy.data.worlds.new('w'); w.use_nodes=True; nt=w.node_tree; bg=nt.nodes['Background']; bg.inputs[0].default_value=lin('B9BEC2'); lp=nt.nodes.new('ShaderNodeLightPath'); mx=nt.nodes.new('ShaderNodeMixShader'); bk=nt.nodes.new('ShaderNodeBackground'); bk.inputs[0].default_value=(.12,.12,.12,1); nt.links.new(lp.outputs[0],mx.inputs[0]); nt.links.new(bk.outputs[0],mx.inputs[1]); nt.links.new(bg.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],nt.nodes['World Output'].inputs[0])
sun=bpy.data.objects.new('sun',bpy.data.lights.new('sun','SUN')); sun.data.energy=2.6; sun.data.angle=0; sun.data.use_shadow=False; sc.collection.objects.link(sun)
c=(0,-.01,.80); V={'正':(0,0,c,.98,1.66,560),'侧':(90,0,c,.62,1.66,560),'背':(180,0,c,.98,1.66,560),'半侧':(-35,6,c,.90,1.66,560),'背半侧':(145,6,c,.90,1.66,560),'底':(0,-90,(0,-.03,.8),.98,.40,560),'03':(192,3,c,.98,1.66,700),'02':(-8,2,(0,0,1.28),.70,.68,1400)}
N={'手':(62,6,(.385,-.075,.745),.24,.20,3000),'脚':(-38,22,(.068,-.045,.06),.26,.20,3000),'膝':(-52,4,(.058,0,.45),.26,.20,3000),'肘':(118,4,(.240,-.010,.975),.26,.20,3000),'肩':(-28,12,(.085,0,1.18),.30,.23,2600),'颈':(-28,6,(0,0,1.25),.34,.26,2400)}
for n,(yaw,pit,c0,wd,h,pp) in {**V,**N}.items():
    if '--' in sys.argv and n not in sys.argv[sys.argv.index('--')+1:]: continue
    for s in S: s.thickness=(.9 if n in N else 1.35)/pp
    t,p=math.radians(yaw),math.radians(pit); back=np.array([math.sin(t)*math.cos(p),-math.cos(t)*math.cos(p),math.sin(p)]); right=np.array([math.cos(t),math.sin(t),0]); up=np.cross(back,right); cd=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',cd); sc.collection.objects.link(o); cd.type='ORTHO'; cd.ortho_scale=max(wd,h); cd.clip_start=.01; pos=np.array(c0)+back*3; o.matrix_world=Matrix([[right[j],up[j],back[j],pos[j]] for j in range(3)]+[[0,0,0,1]]); sc.camera=o
    sun.matrix_world=Vector(back*.60-right*.50+up*.60).to_track_quat('Z','Y').to_matrix().to_4x4(); r.resolution_x=round(wd*pp); r.resolution_y=round(h*pp); r.resolution_percentage=100; r.filepath=TMP+'Dt_%s.png'%n; bpy.ops.render.render(write_still=True)
