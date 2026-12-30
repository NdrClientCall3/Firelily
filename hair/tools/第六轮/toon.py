# 上色加描边：blender -b x.blend --python toon.py -- 前缀 视角,.. 倍数 [线宽px(参考像素)] [背景]
import sys,os,math; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np,zlib; import bl,hv
a=sys.argv[sys.argv.index('--')+1:]; pre,vs,k=a[0],a[1],float(a[2]); lw=float(a[3]) if len(a)>3 else 1.; bg=a[4] if len(a)>4 else 'CECECE'
l=lambda v:v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4
rgb=lambda h:tuple(l(int(h[i:i+2],16)/255) for i in(0,2,4))+(1,)
sc=bpy.context.scene; bl.setup(24); sc.render.film_transparent=False; sc.cycles.max_bounces=8; sc.cycles.transparent_max_bounces=24; sc.cycles.filter_width=1.2
sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_depth='8'; sc.view_settings.view_transform='Standard'
w=sc.world; w.use_nodes=True; t=w.node_tree; t.nodes.clear(); b=t.nodes.new('ShaderNodeBackground'); o=t.nodes.new('ShaderNodeOutputWorld'); t.links.new(b.outputs[0],o.inputs[0]); b.inputs[0].default_value=rgb(bg)
vl=sc.view_layers[0]; vl.use_pass_normal=vl.use_pass_position=vl.use_pass_ambient_occlusion=False; sc.render.use_persistent_data=False
C0=np.array([0,-.005,1.44]); RX=np.array([.165,.155,.19])
H=[o for o in bpy.data.collections['头发'].objects]
class N:
    def __init__(s,m): m.use_nodes=True; s.t=m.node_tree; s.t.nodes.clear()
    def n(s,ty,**kw):
        q=s.t.nodes.new('ShaderNode'+ty)
        for a_,b_ in kw.items(): setattr(q,a_,b_)
        return q
    def l(s,a_,b_): s.t.links.new(a_,b_)
    def m(s,op,*x):
        q=s.n('Math',operation=op)
        for i,v in enumerate(x):
            if isinstance(v,(int,float)): q.inputs[i].default_value=v
            else: s.l(v,q.inputs[i])
        return q.outputs[0]
    def at(s,name,out='Fac',ty='GEOMETRY'): return s.n('Attribute',attribute_name=name,attribute_type=ty).outputs[out]
    def dot(s,x,v):
        q=s.n('VectorMath',operation='DOT_PRODUCT'); s.l(x,q.inputs[0]); q.inputs[1].default_value=v; return q.outputs['Value'],q
    def mix(s,f,x,y):
        q=s.n('MixRGB'); s.l(f,q.inputs[0]) if not isinstance(f,float) else setattr(q.inputs[0],'default_value',f)
        for i,v in((1,x),(2,y)):
            if isinstance(v,tuple): q.inputs[i].default_value=v
            else: s.l(v,q.inputs[i])
        return q.outputs[0]
    def step(s,x,e,w=.004): return s.m('MULTIPLY',1.,s.clamp(s.m('DIVIDE',s.m('SUBTRACT',x,e),w)))
    def clamp(s,x): q=s.n('Clamp'); s.l(x,q.inputs[0]); return q.outputs[0]
    def out(s,c): e=s.n('Emission'); s.l(c,e.inputs[0]); o=s.n('OutputMaterial'); s.l(e.outputs[0],o.inputs[0]); return e,o
DY={}
def nr(n,x):
    z=n.n('TexWhiteNoise',noise_dimensions='1D'); n.l(x,z.inputs['W']); return z.outputs[0]
def hairmat(m,lit,dark,deep,hi,band=False):
    n=N(m); g=n.n('NewGeometry'); pn=n.at('pn','Vector')
    v1=n.n('VectorMath',operation='SCALE'); n.l(pn,v1.inputs[0]); v1.inputs['Scale'].default_value=.82
    v2=n.n('VectorMath',operation='SCALE'); n.l(g.outputs['Normal'],v2.inputs[0]); v2.inputs['Scale'].default_value=.18
    ad=n.n('VectorMath',operation='ADD'); n.l(v1.outputs[0],ad.inputs[0]); n.l(v2.outputs[0],ad.inputs[1])
    d,dn=n.dot(ad.outputs[0],(0,0,1)); DY.setdefault('L',[]).append(dn)
    ao=n.n('AmbientOcclusion',samples=12); ao.inputs['Distance'].default_value=.011
    sh=n.step(d,-.55 if not band else -.5,.01); occ=n.step(ao.outputs['AO'],.42 if not band else .5,.06); occ=occ if band else n.m('MAXIMUM',occ,n.m('SUBTRACT',1.,n.step(n.at('srow'),.13,.02))); f=n.m('MULTIPLY',sh,occ)
    if not band: 
        uvs=n.n('SeparateXYZ'); n.l(n.at('UVMap','Vector'),uvs.inputs[0]); U,VV=uvs.outputs[0],uvs.outputs[1]; sdn=n.at('side')
        def mr(x,a_,b_): q=n.n('MapRange',interpolation_type='SMOOTHSTEP'); n.l(x,q.inputs['Value']); q.inputs['From Min'].default_value=a_; q.inputs['From Max'].default_value=b_; return q.outputs[0]
        w_=n.m('MULTIPLY',n.at('sw'),n.m('ADD',n.m('MULTIPLY',mr(VV,.42,.86),.44),n.m('MULTIPLY',mr(VV,.86,1.),.10))); ed=n.m('ADD',.5,n.m('MULTIPLY',sdn,n.m('SUBTRACT',.5,U)))
        drk=n.m('MULTIPLY',n.m('SUBTRACT',1.,n.step(n.m('SUBTRACT',ed,w_),0.,.012)),n.m('ABSOLUTE',sdn)); f=n.m('MULTIPLY',f,n.m('SUBTRACT',1.,drk))
    f=n.m('MULTIPLY',f,n.m('SUBTRACT',1.,n.at('under')))
    c=n.mix(f,rgb(dark),rgb(lit))
    if hi:
        # 高光：视空间上方的一圈，竖向锯齿光斑
        cu,q1=n.dot(pn,(0,0,1)); DY.setdefault('U',[]).append(q1); cr,q2=n.dot(pn,(0,0,1)); DY.setdefault('R',[]).append(q2)
        uv=n.n('SeparateXYZ'); n.l(n.at('UVMap','Vector'),uv.inputs[0]); wx=n.at('uw'); rid=n.at('rid')
        # 每片正中一簇三到五个短粗锯齿：中间一条实心，上下是长短不一的齿
        def rnd(o): cx=n.n('CombineXYZ'); n.l(idx,cx.inputs[0]); n.l(n.m('ADD',rid,o),cx.inputs[1]); z=n.n('TexWhiteNoise',noise_dimensions='2D'); n.l(cx.outputs[0],z.inputs['Vector']); return z.outputs[0]
        fr=n.m('MULTIPLY',wx,88.); idx=n.m('FLOOR',fr); tri=n.m('SUBTRACT',1.,n.m('ABSOLUTE',n.m('SUBTRACT',n.m('MULTIPLY',n.m('FRACT',fr),2.),1.)))
        ofs=n.m('MULTIPLY',n.m('SUBTRACT',nr(n,rid),.5),.24); du=n.m('ABSOLUTE',n.m('SUBTRACT',uv.outputs[0],n.m('ADD',.5,ofs)))
        win=n.m('SUBTRACT',n.m('MULTIPLY',n.at('hl'),.27),du); core=n.clamp(n.m('MULTIPLY',win,8.))
        dn_=n.m('MULTIPLY',core,n.m('ADD',.034,n.m('MULTIPLY',n.m('POWER',tri,.8),n.m('ADD',.05,n.m('MULTIPLY',rnd(0.),.10))))); up_=n.m('MULTIPLY',core,n.m('ADD',.034,n.m('MULTIPLY',n.m('POWER',tri,.8),n.m('ADD',.02,n.m('MULTIPLY',rnd(9.),.07)))))
        df=n.m('SUBTRACT',cu,n.m('ADD',.47,n.m('MULTIPLY',n.m('SUBTRACT',nr(n,n.m('ADD',rid,5.)),.5),.05)))
        h=n.m('MULTIPLY',n.step(n.m('ADD',df,dn_),0.,.006),n.step(n.m('SUBTRACT',up_,df),0.,.006)); h=n.m('MULTIPLY',h,n.step(win,0.,.01)); h=n.m('MULTIPLY',h,n.m('MULTIPLY',f,n.step(n.at('srow'),.16,.02))); c=n.mix(n.m('MULTIPLY',h,.95),c,rgb(hi))
    inn=n.at('inner'); c=n.mix(inn,c,n.mix(f,rgb(deep),rgb(dark)) if False else rgb(deep)); n.out(c)
hairmat(bpy.data.materials['hair'],'EFCF97','C99E6D','B0845A','FBE8C6'); hairmat(bpy.data.materials['band'],'FAFAF8','C6CEE4','C6CEE4',None,True)
ol=bpy.data.materials.new('发线'); n=N(ol); e,oo=n.out(n.n('RGB').outputs[0]); n.t.nodes['RGB'].outputs[0].default_value=rgb('4F3021'); tr=n.n('BsdfTransparent'); mx=n.n('MixShader'); g=n.n('NewGeometry'); n.l(g.outputs['Backfacing'],mx.inputs[0]); n.l(e.outputs[0],mx.inputs[1]); n.l(tr.outputs[0],mx.inputs[2]); n.l(mx.outputs[0],oo.inputs[0])
SOL=[]; NU=bpy.data.materials.new('空'); n=N(NU); _o=n.n('OutputMaterial'); n.l(n.n('BsdfTransparent').outputs[0],_o.inputs[0])
for o in H:
    me=o.data; V=np.zeros(len(me.vertices)*3); me.vertices.foreach_get('co',V); V=V.reshape(-1,3); p=(V-C0)/RX**2; p/=np.linalg.norm(p,axis=1,keepdims=True)
    x=me.attributes.new('pn','FLOAT_VECTOR','POINT'); x.data.foreach_set('vector',p.astype(np.float32).ravel())
    uv=np.zeros(len(me.loops)*2); me.uv_layers[0].data.foreach_get('uv',uv); uv=uv.reshape(-1,2); li=np.zeros(len(me.loops),int); me.loops.foreach_get('vertex_index',li); u=np.zeros(len(V)); u[li]=uv[:,0]
    K=me.get('W',.03) if False else np.ptp(V,axis=0).max()*.12
    x=me.attributes.new('uw','FLOAT','POINT'); x.data.foreach_set('value',(u*o.get('W',.03)).astype(np.float32))
    x=me.attributes.new('rid','FLOAT','POINT'); x.data.foreach_set('value',np.full(len(V),zlib.crc32(o.name.encode())%97,np.float32))
    if o.name=='衬底' or o.name.startswith('发根线'): continue
    h=bpy.data.objects.new(o.name+'_线',me.copy()); bpy.context.scene.collection.objects.link(h)
    for g_ in o.vertex_groups: h.vertex_groups.new(name=g_.name)
    h.visible_shadow=h.visible_diffuse=h.visible_glossy=False; h.data.materials.clear(); h.data.materials.append(ol); 
    import bmesh; bm=bmesh.new(); bm.from_mesh(h.data); dl=bm.verts.layers.deform.active; gi=o.vertex_groups['ow'].index; bmesh.ops.delete(bm,geom=[f for f in bm.faces if min(v[dl].get(gi,0) for v in f.verts)<.04 and max(v[dl].get(gi,0) for v in f.verts)<.6 and (max(v.co.z for v in f.verts)>1.5 or max(v[dl].get(gi,0) for v in f.verts)<.01)],context='FACES_ONLY'); bm.to_mesh(h.data); bm.free()
    h.data.flip_normals(); m=h.modifiers.new('线','DISPLACE'); m.mid_level=0; m.direction='NORMAL'; m.vertex_group='ow'; SOL.append(m)
    if 'sharp_edge' in h.data.attributes: h.data.attributes.remove(h.data.attributes['sharp_edge'])
LW0=.0011
heads=[(o,m) for o in bpy.data.objects for m in o.modifiers if m.type=='DISPLACE' and '描边' in o.name]
for v in vs.split(','):
    c=hv.get(v); y=(c['yaw']+180)%360-180; pix=bl.S/c['scale']
    for m in SOL: m.strength=-lw*pix
    r,u,b=bl.cam_dir(c['yaw'],c['pitch']); q=math.radians(c.get('roll',0)); r,u=r*math.cos(q)+u*math.sin(q),u*math.cos(q)-r*math.sin(q)
    L=np.array([-.35,-.45,.82]); L=r*-.42+u*.62+b*.66; L/=np.linalg.norm(L)
    for x in DY['L']: x.inputs[1].default_value=L
    for x in DY['U']: x.inputs[1].default_value=u
    for x in DY['R']: x.inputs[1].default_value=r
    for s,h in (('R',y<-20 or y>65),('L',y>=-20 or y<-65)):
        o=bpy.data.objects.get('鼻影_'+s)
        if o: o.hide_render=h
    for o in bpy.data.objects:
        if o.type=='MESH' and o.data.shape_keys:
            for kb in o.data.shape_keys.key_blocks[1:]: kb.value=c.get('gaze',{}).get(kb.name,0)
    for o in [o for o in bpy.data.objects if o.type=='CAMERA']: bpy.data.objects.remove(o)
    bl.camera(c,*c['wh'],k); bl.render(os.path.abspath(pre+'_'+v+'.png'))
