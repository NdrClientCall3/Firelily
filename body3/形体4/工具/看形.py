# blender -b --factory-startup --python 看形.py -- 点.npz|- 输出.png [hair] [cloth] [wire] [h=1000] [crop=z0,z1] [cx=..] [cols=8] 角度...   角度写 yaw 或 yaw/pitch；0 正 90 她的左侧 180 背
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
import bpy,numpy as np,math
from mathutils import Matrix
R='G:/Firelily_game/model3d/'; HERE=R+'body3/形体4/'
def load(npz=None,hair=True):
    d=np.load(npz) if npz and npz!='-' else None; bpy.ops.wm.open_mainfile(filepath=HERE+('起点.blend' if d is None or len(d['P'])==3898 else '工具/加圈.blend')); ob=bpy.data.objects['头身']; me=ob.data
    if d is not None: setP(ob,d['P']); me.polygons.foreach_set('material_index',d['mi'].astype(np.int32))
    a=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',a); faceattr(ob,a.reshape(-1,3))
    for o in list(bpy.data.objects):
        if '描边' in o.name or '低面' in o.name or '遮片' in o.name or '脚_细线' in o.name: bpy.data.objects.remove(o)
    if hair:
        with bpy.data.libraries.load(R+'hair2/火莉莉_头发.blend') as (s,t): t.objects=[n for n in s.objects if n.split('.')[0].split('_')[0] in('刘海','后片','头带','头皮','头顶','耳上','里层','飘','鬓')]
        for o in t.objects: o.parent=None; [o.modifiers.remove(m) for m in list(o.modifiers)]; bpy.context.scene.collection.objects.link(o)
    return ob
def setP(ob,P):
    me=ob.data; n=len(me.vertices); a=np.empty(n*3); me.vertices.foreach_get('co',a); D=P-a.reshape(-1,3)
    if me.shape_keys:
        for k in me.shape_keys.key_blocks: q=np.empty(n*3); k.data.foreach_get('co',q); k.data.foreach_set('co',(q.reshape(-1,3)+D).ravel())
    me.vertices.foreach_set('co',P.ravel()); me.update()
GC={'hair':(.55,.55,.55),'band':(.75,.75,.75),'lash':(.03,.03,.03),'iris':(.09,.09,.1),'crease':(.12,.12,.12),'mline':(.12,.12,.12),'brow':(.22,.22,.22),'white':(.62,.62,.62),'spark':(1,1,1),'lidshade':(.4,.4,.4),'mouthin':(.1,.1,.1),'noseside':(.35,.35,.35),'face':(.50,.50,.50),'ear':(.45,.45,.45),'form':(.36,.37,.39),'skin':(.52,.51,.50),'nail':(.52,.51,.50)}
FLAT={'lash','iris','crease','mline','brow','white','spark','lidshade','mouthin','noseside'}
def facemat():
    """脸平涂（不出碎影），往脖子去渐渐变回灰模"""
    m=bpy.data.materials.new('灰_face'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new; o=N('ShaderNodeOutputMaterial'); e=N('ShaderNodeEmission'); e.inputs[0].default_value=(.47,.47,.47,1) if CLAY else (.56,.555,.55,1); d=N('ShaderNodeGroup' if CLAY else 'ShaderNodeBsdfDiffuse')
    if CLAY: d.node_tree=clay()
    d.inputs[0].default_value=(.52,.51,.50,1); mx=N('ShaderNodeMixShader'); at=N('ShaderNodeAttribute'); at.attribute_name='平涂'; L(at.outputs['Fac'],mx.inputs[0]); L(d.outputs[0],mx.inputs[1]); L(e.outputs[0],mx.inputs[2]); L(mx.outputs[0],o.inputs[0]); return m
def faceattr(o,P):
    me=o.data; k=np.clip((P[:,2]-1.288+.45*np.clip(-(P[:,1]+.066),-.045,.012))/.012,0,1); a=me.attributes.new('平涂','FLOAT','POINT'); a.data.foreach_set('value',(k*k*(3-2*k)).astype(np.float32))
泥=None
灯=dict(L1=(-.30,-.62,.74),L2=(.55,-.75,.05),k=(.07,.84,.20),spec=.20,pw=22.,edge=.72)
def clay():
    """泥塑灰模的光：正上方软光加补光，边缘转暗，带一点油光。方向跟着镜头，在 shoot 里更新"""
    global 泥
    if 泥: return 泥
    g=泥=bpy.data.node_groups.new('泥光','ShaderNodeTree'); g.interface.new_socket('色',in_out='INPUT',socket_type='NodeSocketColor'); g.interface.new_socket('光',in_out='OUTPUT',socket_type='NodeSocketShader'); N=g.nodes.new; L=g.links.new
    I=N('NodeGroupInput'); O=N('NodeGroupOutput'); G=N('ShaderNodeNewGeometry')
    def vec(nm): v=N('ShaderNodeCombineXYZ'); v.name=nm; return v.outputs[0]
    def dot(nm): d=N('ShaderNodeVectorMath'); d.operation='DOT_PRODUCT'; L(G.outputs['Normal'],d.inputs[0]); L(vec(nm),d.inputs[1]); return d.outputs['Value']
    def m(op,a,b=None):
        x=N('ShaderNodeMath'); x.operation=op
        for i,v in enumerate((a,b)):
            if v is None: continue
            if isinstance(v,(int,float)): x.inputs[i].default_value=v
            else: L(v,x.inputs[i])
        return x.outputs[0]
    wrap=lambda d,w:m('MAXIMUM',m('DIVIDE',m('ADD',d,w),1+w),0.)
    k0,k1,k2=灯['k']; lit=m('ADD',m('ADD',m('MULTIPLY',wrap(dot('L1'),.12),k1),m('MULTIPLY',wrap(dot('L2'),.3),k2)),k0)
    fc=m('MAXIMUM',dot('V'),0.); ed=m('ADD',m('MULTIPLY',m('POWER',fc,.75),灯['edge']),1-灯['edge']); ao=N('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value=.05; ao.samples=16
    lit=m('MULTIPLY',m('MULTIPLY',lit,ed),m('ADD',m('MULTIPLY',ao.outputs['AO'],.75),.25)); sp=m('MULTIPLY',m('POWER',m('MAXIMUM',dot('H'),0.),灯['pw']),灯['spec'])
    mu=N('ShaderNodeVectorMath'); mu.operation='SCALE'; L(I.outputs[0],mu.inputs[0]); L(lit,mu.inputs['Scale']); ad=N('ShaderNodeVectorMath'); L(mu.outputs[0],ad.inputs[0]); L(sp,ad.inputs[1]); e=N('ShaderNodeEmission'); L(ad.outputs[0],e.inputs[0]); L(e.outputs[0],O.inputs[0]); return g
CLAY=False
def aim(right,up,back):
    n=lambda v:v/np.linalg.norm(v); w=lambda v:n(v[0]*right-v[1]*back+v[2]*up); a,b=w(灯['L1']),w(灯['L2'])
    for k,v in(('L1',a),('L2',b),('V',back),('H',n(a+back))):
        for i in range(3): 泥.nodes[k].inputs[i].default_value=v[i]
def mat(n,c,flat=False):
    if CLAY and not flat:
        m=bpy.data.materials.new('灰_'+n); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); o=nt.nodes.new('ShaderNodeOutputMaterial'); q=nt.nodes.new('ShaderNodeGroup'); q.node_tree=clay(); q.inputs[0].default_value=(*c,1); nt.links.new(q.outputs[0],o.inputs[0]); return m
    m=bpy.data.materials.new('灰_'+n); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); o=nt.nodes.new('ShaderNodeOutputMaterial'); s=nt.nodes.new('ShaderNodeEmission' if flat else 'ShaderNodeBsdfDiffuse'); s.inputs['Color'].default_value=(*c,1); nt.links.new(s.outputs[0],o.inputs[0]); return m
def greys(two=True):
    sk={}
    for o in bpy.data.objects:
        if o.type!='MESH': continue
        for i,m in enumerate(o.data.materials):
            n=(m.name if m else 'x').split('.')[0]
            if n.startswith('灰_') or n.startswith('衣_'): continue
            if n not in sk: sk[n]=facemat() if n in('face','ear') else mat(n,GC['skin'] if n=='form' and CLAY else GC.get(n,(.50,.50,.50)),n in FLAT)
            o.data.materials[i]=sk[n]
def stage(sun=(-.75,-.62,.55),pw=2.6,amb=.36,shadow=True):
    sc=bpy.context.scene; r=sc.render; r.engine='BLENDER_EEVEE_NEXT'; sc.eevee.taa_render_samples=48; sc.view_settings.view_transform='Standard'; r.film_transparent=False; r.image_settings.color_mode='RGB'
    for o in list(bpy.data.objects):
        if o.type=='LIGHT': bpy.data.objects.remove(o)
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; nt=w.node_tree; bg=nt.nodes['Background']; lp=nt.nodes.new('ShaderNodeLightPath'); mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.inputs[6].default_value=(amb,amb,amb*1.02,1); mx.inputs[7].default_value=(.36,.36,.37,1); nt.links.new(lp.outputs['Is Camera Ray'],mx.inputs[0]); nt.links.new(mx.outputs[2],bg.inputs[0])
    from mathutils import Vector
    L=bpy.data.lights.new('sun','SUN'); L.energy=pw; L.angle=.35; L.use_shadow=shadow; L.shadow_filter_radius=2; o=bpy.data.objects.new('sun',L); sc.collection.objects.link(o); o.rotation_mode='QUATERNION'
    global 补
    补=[]
    for dv,e in FILL:
        l=bpy.data.lights.new('fill','SUN'); l.energy=e; l.angle=1.2; l.use_shadow=False; q=bpy.data.objects.new('fill',l); sc.collection.objects.link(q); q.rotation_mode='QUATERNION'; 补.append((q,dv))
    return o,Vector(sun)
FILL=[]; 补=[]
def shoot(sun,dirv,yaw,pit,c,w,h,px,f):
    """灯跟着镜头转：永远从画面左前上方来"""
    sc=bpy.context.scene; t,p=math.radians(yaw),math.radians(pit); back=np.array([math.sin(t)*math.cos(p),-math.cos(t)*math.cos(p),math.sin(p)]); right=np.array([math.cos(t),math.sin(t),0]); up=np.cross(back,right)
    d=dirv[0]*right-dirv[1]*back+dirv[2]*up
    from mathutils import Vector
    sun.rotation_quaternion=Vector(d).to_track_quat('Z','Y')
    if 泥: aim(right,up,back)
    for q,v in 补: q.rotation_quaternion=Vector(v[0]*right-v[1]*back+v[2]*up).to_track_quat('Z','Y')
    cm=bpy.data.objects.get('镜') or bpy.data.objects.new('镜',bpy.data.cameras.new('镜'))
    if cm.name not in sc.collection.objects: sc.collection.objects.link(cm)
    cm.data.type='ORTHO'; cm.data.ortho_scale=max(w,h); cm.data.clip_start=.01; cm.data.clip_end=30; pos=np.array(c)+back*5
    cm.matrix_world=Matrix([[right[i],up[i],back[i],pos[i]] for i in range(3)]+[[0,0,0,1]]); sc.camera=cm; r=sc.render
    k=px/max(w,h); r.resolution_x=round(w*k); r.resolution_y=round(h*k); r.filepath=f; bpy.ops.render.render(write_still=True)
def sheet(fs,out,cols):
    I=[]
    for f in fs: im=bpy.data.images.load(f); a=np.empty(len(im.pixels),np.float32); im.pixels.foreach_get(a); I.append(a.reshape(im.size[1],im.size[0],-1)[::-1]); bpy.data.images.remove(im)
    hh=max(i.shape[0] for i in I); ww=max(i.shape[1] for i in I); rows=(len(I)+cols-1)//cols; O=np.full((hh*rows,ww*min(cols,len(I)),4),.64,np.float32); O[...,3]=1
    for k,i in enumerate(I): y,x=k//cols*hh,k%cols*ww; O[y:y+i.shape[0],x:x+i.shape[1],:i.shape[2]]=i
    im=bpy.data.images.new('s',O.shape[1],O.shape[0]); im.pixels.foreach_set(O[::-1].ravel()); im.filepath_raw=out; im.file_format='PNG'; im.save(); [os.remove(f) for f in fs]
def quad(f): return np.array([g if len(g)==4 else (list(g)+[g[-1]])[:4] for g in f]) if isinstance(f,list) else f
def dress(ob,npz,cloth=True,pose=None):
    """套代衣；pose 给了就连身体、头发、五官一起摆"""
    import 骨 as G,代衣 as C
    d=np.load(npz); P=d['P'] if 'tag' in d else d['P']; W,t=d['W'],d['t']; G.关节.update({k:tuple(v) for k,v in zip(d['关节名'],d['关节'])}); vg=[ob.vertex_groups.new(name='w_'+b) for b in G.骨]+[ob.vertex_groups.new(name='w_t')]
    for i,g in enumerate(vg):
        q=W[:,i] if i<len(G.骨) else np.where(t<-.5,0,np.clip(t,-.2,2.2)/4+.25)
        for v in np.nonzero(q>1e-5)[0]: g.add([int(v)],float(q[v]),'REPLACE')
    bpy.context.view_layer.update(); e=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); n=len(e.data.vertices); w=np.zeros((n,len(vg))); base=vg[0].index
    for v in e.data.vertices:
        for g in v.groups:
            if g.group>=base: w[v.index,g.group-base]=g.weight
    q=w[:,-1]; t=np.where(q>.12,(q-.25)*4,-1); w=w[:,:-1]/w[:,:-1].sum(1)[:,None]
    P,F,mi,R=C.make(ob,t); M=None
    if pose: import 姿势 as Z; M=G.mats(*Z.get(pose))
    S=(lambda p,u:G.skin(p,w[u],M)) if pose else (lambda p,u:p); cm=[mat('衣_a',(.56,.56,.57) if CLAY else (.62,.62,.63)),mat('衣_b',(.46,.46,.48) if CLAY else (.40,.41,.44))]
    for m,nm in zip(cm,'ab'): m.name='衣_'+nm
    坐着=pose=='坐'
    if 坐着:
        凳=Z.凳面(M); bpy.ops.mesh.primitive_cube_add(size=1,location=(0,Z.凳前+Z.凳深/2,凳/2)); bx=bpy.context.object; bx.name='凳'; bx.scale=(Z.凳宽,Z.凳深,凳); bpy.ops.object.transform_apply(scale=True); bx.data.materials.append(mat('衣_c',(.50,.50,.51))); bx.data.materials[0].name='衣_c'; bv=bx.modifiers.new('b','BEVEL'); bv.width=.006; bv.segments=4
        体区=Z.区(P,w); Qb=Z.摆(P,w,M); Qb,挤=Z.坐.压凳(Qb,F,体区,凳+.0035,Z.凳前); print('凳面高',round(凳,4),'挤出 毫米',round(挤*1000,1),'体积 站/坐 升',round(Z.坐.体积(P,F)*1000,3),round(Z.坐.体积(Qb,F)*1000,3)); np.savez(npz[:-4]+'_坐面.npz',P=Qb,F=F,凳=凳)
    if not pose: np.savez(npz[:-4]+'_面.npz',P=P,F=F,arm=t,衣=R[0][1],裤=R[1][1])
    if cloth and not pose:
        for (nm,q,f,u),m in zip(R,cm): C.add(nm,q,f,m)
    elif cloth:
        import 布 as Bu; st=8 if pose else 1; pz=Z.姿[pose] if pose else None; f1=4+st*4 if pose else 5; f2=f1+(16 if pose else 26)
        MM=[G.mats(*Z.part(pose,k/st)) for k in range(st+1)] if pose else None
        def one(p,ww,m_,k,ff):
            q=Z.摆(p,ww,m_)
            if 坐着: h=Z.凳面(m_)+(.0035 if ff is F else .0010)-.05*(1-k); q=Z.坐.压凳(q,ff,Z.区(p,ww),h,Z.凳前 if k==1 else None,量=挤*k)[0]
            return q
        sk=lambda p,u,ff=F:[p]+[one(p,w[u],m_,(k+1)/st,quad(ff)) for k,m_ in enumerate(MM[1:])] if pose else [p]
        Qp=Qb if 坐着 else Z.摆(P,w,M)
        body=Bu.obj('碰撞身体',P,F); Bu.anim(body,sk(P,slice(None)),4,f1); Bu.collide(body)
        nm,q,f,u=R[1]; e=sk(q,u,f)[-1]; e=Bu.calm(e,f,Qp,F,.0046,n=16,凳=凳 if 坐着 else None,贴=.0070 if 坐着 else None); so=C.add(nm,e,f,cm[1]); so_e,so_f=e,f; sh=Bu.obj('碰撞裤',q,f)
        Bu.anim(sh,sk(q,u,f)[:-1]+[e] if pose else [q,e],4,f1); Bu.collide(sh)
        nm,q,f,u=R[0]; nk=q[:,2]-(1.249+.36*(q[:,1]+.045)); e=Bu.sim(nm,sk(q,u,f),f,np.clip((nk+.012)/.008,0,1)*(np.abs(q[:,0])<.075),[body],cm[0],f1,f2,bend=2.5,ease=.0); e=Bu.calm(e,f,Qp,F,.0070,n=26,凳=凳 if 坐着 else None,外=(so_e,so_f)); C.add(nm,e,f,cm[0]); [bpy.data.objects.remove(x) for x in(body,sh)]; bpy.context.scene.frame_set(1)
    if pose:
        me=bpy.data.meshes.new('摆好'); P_=P; me.from_pydata((Qb if 坐着 else Z.摆(P,w,M)).tolist(),[],(F[见:=~((P[F][:,:,2]>.670).all(1)&(P[F][:,:,2]<1.16).all(1)&(t[F]<-.5).all(1)&(np.abs(P[F][:,:,0])<.125).all(1)) if cloth else np.ones(len(F),bool)]).tolist()); mi=mi[见]; F=F[见]; me.polygons.foreach_set('material_index',mi);      # 衣服盖住的皮肤不画，免得透出来
        me.polygons.foreach_set('use_smooth',np.ones(len(F),bool)); [me.materials.append(m) for m in ob.data.materials]
        o=bpy.data.objects.new('摆好',me); faceattr(o,P_); bpy.context.scene.collection.objects.link(o); ob.hide_render=True; H4=M['头']
        for x in bpy.data.objects:
            if x.type=='MESH' and x not in(o,ob) and not x.name.startswith(('代衣','凳')): x.matrix_world=Matrix(H4.tolist())@x.matrix_world
POSE={}
if __name__=='__main__':
    a=sys.argv[sys.argv.index('--')+1:]; src,out=a[:2]; op=dict(x.split('=') for x in a[2:] if '=' in x); fl={x for x in a[2:] if x.isalpha()}; ang=[x for x in a[2:] if x not in fl and '=' not in x]
    if 'clay' in fl or 'rake' in fl: CLAY=True
    if 'rake' in fl: 灯.update(L1=(-.88,-.30,.36),L2=(.80,-.50,.10),k=(.06,.95,.22),spec=.05,edge=.35)
    ob=load(src,'hair' in fl); lv=int(op.get('sub',1 if 'pose' in op else 2))
    for m in ob.modifiers:
        if m.type=='SUBSURF': m.levels=m.render_levels=lv
    for p in ob.data.polygons: p.use_smooth=True
    for o in bpy.data.objects:
        if o.name.startswith('耳影'): o.hide_render=True
    if 'neck' in fl: ob.hide_render=False
    if 'cloth' in fl or 'pose' in op: dress(ob,src,'cloth' in fl,op.get('pose'))
    if 'nude' not in fl or 1:
        greys()
    if 'bones' in fl:
        import 骨架 as S; d=np.load(src); c,O=S.make(dict(zip(d['关节名'],d['关节']))); m=mat('骨',(.80,.72,.52)); [o.data.materials.clear() or o.data.materials.append(m) for o in O]
        if 'only' in fl:
            for o in bpy.data.objects:
                if o.type=='MESH' and o not in O: o.hide_render=True
    if 'wire' in fl:
        o2=ob.copy(); o2.data=ob.data.copy(); bpy.context.scene.collection.objects.link(o2); o2.modifiers[-1].levels=o2.modifiers[-1].render_levels=1; w=o2.modifiers.new('w','WIREFRAME'); w.thickness=.0009; w.offset=.6; o2.data.materials.clear(); o2.data.materials.append(mat('wire',(.03,.03,.03),True))
    if 'ref' in fl: FILL[:]=[((.45,-.8,.25),.75)]; op.setdefault('sun','-.30,-.72,.70'); op.setdefault('pw','2.0'); op.setdefault('amb','.20')      # 参考那种正上方软光，边缘转暗
    if 'side' in fl: FILL[:]=[((.8,-.55,.2),.55),((0,-1,.1),.35)]; op.setdefault('sun','-.92,-.38,.40'); op.setdefault('pw','2.3'); op.setdefault('amb','.20')     # 侧光，看起伏
    sun,dv=stage(tuple(float(v) for v in op.get('sun','-.75,-.62,.55').split(',')),float(op.get('pw',2.6)),float(op.get('amb',.36))); z0,z1=[float(v) for v in op.get('crop','-0.03,1.63').split(',')]; h=z1-z0; w=float(op.get('w',.80)); px=int(op.get('h',900)); fs=[]
    for i,v in enumerate(ang):
        y,p=([float(t) for t in v.split('/')]+[0])[:2]; f=out[:-4]+f'_{i}.png'; shoot(sun,dv,y,p,(float(op.get('cx',0)),float(op.get('cy',-.02)),(z0+z1)/2),w,h,int(px*max(w,h)/h),f); fs.append(f)
    sheet(fs,out,int(op.get('cols',8)))
