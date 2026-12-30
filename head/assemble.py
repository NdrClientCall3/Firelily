# blender -b --factory-startup --python assemble.py -- 特征.pkl 输出.blend
import sys,os,pickle; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(H,'tools'))
import bpy,numpy as np; from bl import *
src,out=sys.argv[sys.argv.index('--')+1:][:2]; d=pickle.load(open(src,'rb')); clear(); sc=bpy.context.scene
hx=lambda s:tuple((lambda v:v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4)(int(s[i:i+2],16)/255) for i in(0,2,4))+(1,)
COL=dict(white='FBFCFE',lidshade='C6CAD6',spark='FFFFFF',lash='35211F',crease='8A5148',brow='86632F',mline='5E3A34',noseside='E3A797',mouthin='8E4640',ear='E8AE9D',outline='4A2C26')
SK,SD,BL=hx('FCE6D6'),hx('EFB6A2'),hx('F9BFB4')
def mat(n):
    if n in bpy.data.materials: return bpy.data.materials[n]
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N=t.nodes.new; o=N('ShaderNodeOutputMaterial'); em=N('ShaderNodeEmission'); t.links.new(em.outputs[0],o.inputs[0]); m.diffuse_color=hx(COL.get(n,'FCE6D6'))
    if n=='iris':
        i=N('ShaderNodeTexImage'); i.image=bpy.data.images.load(os.path.join(H,'iris.png')); i.image.pack(); t.links.new(i.outputs[0],em.inputs[0]); m.diffuse_color=hx('3F6EA5')
    elif n in('face','ear'):
        # 两段卡通明暗：头空间固定灯 + 偏置；脸红用顶点色
        g=N('ShaderNodeNewGeometry'); dt=N('ShaderNodeVectorMath'); dt.operation='DOT_PRODUCT'; L=np.array([-.04,-.36,.93]); dt.inputs[1].default_value=L/np.linalg.norm(L); t.links.new(g.outputs['Normal'],dt.inputs[0])
        a=N('ShaderNodeAttribute'); a.attribute_name='_SB'; ad=N('ShaderNodeMath'); t.links.new(dt.outputs['Value'],ad.inputs[0]); t.links.new(a.outputs['Fac'],ad.inputs[1])
        st=N('ShaderNodeMapRange'); st.inputs[1].default_value=-.03; st.inputs[2].default_value=.03; mk=lambda k:(lambda q:(setattr(q,'attribute_name',k),q)[1])(N('ShaderNodeAttribute')); w1,l1=mk('wb'),mk('line'); mz=N('ShaderNodeMix'); mz.data_type='FLOAT'; t.links.new(w1.outputs['Fac'],mz.inputs[0]); t.links.new(ad.outputs[0],mz.inputs[2]); t.links.new(l1.outputs['Fac'],mz.inputs[3]); t.links.new(mz.outputs[0],st.inputs[0])
        b=N('ShaderNodeAttribute'); b.attribute_name='blush'; m1=N('ShaderNodeMix'); m1.data_type='RGBA'; m1.inputs[6].default_value=SK if n=='face' else hx(COL['ear']); m1.inputs[7].default_value=BL; t.links.new(b.outputs['Fac'],m1.inputs[0])
        m2=N('ShaderNodeMix'); m2.data_type='RGBA'; m2.inputs[6].default_value=SD if n=='face' else hx('D98F7E'); t.links.new(st.outputs[0],m2.inputs[0]); t.links.new(m1.outputs[2],m2.inputs[7]); t.links.new(m2.outputs[2],em.inputs[0])
    elif n=='film':
        em.inputs[0].default_value=SK; at=N('ShaderNodeAttribute'); at.attribute_type='OBJECT'; at.attribute_name='alpha'; tr=N('ShaderNodeBsdfTransparent'); mx=N('ShaderNodeMixShader'); t.links.new(at.outputs['Fac'],mx.inputs[0]); t.links.new(tr.outputs[0],mx.inputs[1]); t.links.new(em.outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],o.inputs[0])
    elif n=='outline':
        em.inputs[0].default_value=hx(COL[n]); g=N('ShaderNodeNewGeometry'); tr=N('ShaderNodeBsdfTransparent'); mx=N('ShaderNodeMixShader'); t.links.new(g.outputs['Backfacing'],mx.inputs[0]); t.links.new(em.outputs[0],mx.inputs[1]); t.links.new(tr.outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],o.inputs[0]); m.use_backface_culling=True
    else: em.inputs[0].default_value=hx(COL[n])
    if n in('iris','spark','lash','crease','brow','lidshade'):
        at=N('ShaderNodeAttribute'); at.attribute_type='OBJECT'; at.attribute_name='fade'; tr=N('ShaderNodeBsdfTransparent'); mx=N('ShaderNodeMixShader'); t.links.new(at.outputs['Fac'],mx.inputs[0]); t.links.new(em.outputs[0],mx.inputs[1]); t.links.new(tr.outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],o.inputs[0])
    return m
P,names=d['P'],d['names']; ob=mesh('头',P,d['F'],sub=1); me=ob.data
for n in('face','mouthin','ear','lash'): me.materials.append(mat(n))
for p,m in zip(me.polygons,d['mat']): p.material_index=m
sp=[x.replace('F:','').replace('|','/').split('/') for x in names]
def soft(f): return np.array([np.mean([f(q) for q in s]) for s in sp])
neck={'p1':1.6,'p2':1.6,'m0':.6,'h7':1.5,'h8':1.5,'h9':1.5,'h10':1.5,'h11':1.5,'h0':1.5,'g7':1.5,'g8':1.5,'g9':1.5,'g10':1.5,'g11':1.5,'g0':1.5,'n1':-1.2,'n2':-1.2,'Hw':-1,'H6':-1,'Gw':-1,'G6':-1.1,'G5':-.55,'H5':-.8,'H4':-.2,'n3':-.9}; nb=lambda q:next((v for k,v in neck.items() if q.startswith(k)),0.)
X,f,Z=np.abs(P[:,0]),P[:,1],P[:,2]
ear=np.array([any(any(q.startswith(t) and q[len(t):][:1].isdigit() for t in('o','ie','k','ve','ae','ye')) or q in('yca','ycb') for q in s) for s in sp])
ss=lambda t,a,b:(lambda u:u*u*(3-2*u))(np.clip((t-a)/(b-a),0,1))
sb=1.6*ear+soft(nb)+.8*ss(f,-70,70)*ss(Z,-20,12)+.12*ss(-f,20,100)+.6*np.exp(-(X/34)**4)*ss(Z,25,45)*ss(f,150,180)+.5*ear; blush=.6*np.exp(-(((X-84)/27)**2+((Z-114)/16)**2)**1.1)*(f>80)
zl=np.interp(f,[-150,-100,-60,-38,0,30,43,58,91,127,170,205],[240,193,155,136,124,104,86,62,34,16,2,-10]); line=(Z-zl)/30; wb=1.-ear*1.; nk=soft(lambda q:1. if q[:2] in('n1','n2','n3','Hw','Gw','H6') or q in('G6','H5') else 0.); line=line*(1-nk)-nk*.8      # 影形按设计线走（后脑下沿到耳后、下颌线）
for n,v in(('_SB',sb),('blush',blush),('wb',wb),('line',line)): a=me.attributes.new(n,'FLOAT','POINT'); a.data.foreach_set('value',np.asarray(v,np.float32))
def addkeys(q,K,conv=to_world):
    q.shape_key_add(name='Basis',from_mix=False)
    for k,W in K.items(): kb=q.shape_key_add(name=k,from_mix=False); kb.data.foreach_set('co',conv(W).ravel().astype(np.float32)); kb.value=0
addkeys(ob,d['keys'])
# 描边粗细：眼口内侧和耳内不要，耳前缘、下颌和脖子的夹角收到 0，免得冒短线
import re
TW={'H5':.02,'n1_5':.02,'N5':.05,'N6':.05,'Nx':.05,'N7':.05,'d10':.02,'e10':.05,'e11':.05,'e0':.05,'e1':.05,'e2':.2,'H6':.12,'Hw':.2,'Gw':.6,'G6':.75,'r9':.05,'r8':.05,'r7':.4,'r10':.25,'n1_6':.3,'n1_w':.4,'n1_10':.6,'q0':.6,'q7':.02,'k7':.1,'o7':.7,'o0':.55,'k0':.6}
def thin(q):
    if (q[0] in 'hgpl' and q[1:2].isdigit()) or q[:2]=='pc' or q in('m01','m02','m03','m04','m05') or re.match(r'(ie|ve|ae|ye|yc)',q) or q in('q8','q9','k8','k9','o8','o9'): return 0.
    if q in TW: return TW[q]
    if q[:2]=='m0': return .4
    if q[0]=='d' and q[1:].isdigit(): return .05
    if q[0]=='e' and q[1:].isdigit(): return .6
    return 1.
w=np.array([min(thin(q) for q in s_) for s_ in sp]); keep=w>.01; idx=-np.ones(len(P),int); idx[keep]=np.arange(keep.sum()); hF=[[int(idx[v]) for v in f] for f in d['F'] if all(keep[v] for v in f)]
hu=mesh('描边壳',P[keep],hF,sub=1); hu.data.materials.append(mat('outline')); hu.data.flip_normals(); addkeys(hu,{k:v[keep] for k,v in d['keys'].items()})
vg=hu.vertex_groups.new(name='描边')
for i,v in enumerate(w[keep]): vg.add([i],float(v),'REPLACE')
dm=hu.modifiers.new('描边','DISPLACE'); dm.direction='NORMAL'; dm.mid_level=0; dm.strength=-2.3*S; dm.vertex_group='描边'
for n,(V,F,m,x) in d['O'].items():
    q=mesh(n,V,F,mirror=False,sub=0); q.data.materials.append(mat(m))
    if 'uv' in x:
        u=q.data.uv_layers.new(name='UV'); vi=np.zeros(len(q.data.loops),int); q.data.loops.foreach_get('vertex_index',vi); u.data.foreach_set('uv',np.asarray(x['uv'],np.float32)[vi].ravel())
    for an,av in x.get('attr',{}).items(): at=q.data.attributes.new(an,'FLOAT','POINT'); at.data.foreach_set('value',np.asarray(av,np.float32))
    if 'keys' in x: addkeys(q,x['keys'])
    if m=='film':
        q['alpha']=0.; q.hide_render=True; r=mesh(n+'_边',V,F,mirror=False,sub=0); r.data.materials.append(mat('outline')); r.data.flip_normals(); r.hide_render=True; z=r.modifiers.new('描边','DISPLACE'); z.direction='NORMAL'; z.mid_level=0; z.strength=-2.3*S; g_=r.vertex_groups.new(name='描边'); [g_.add([i],float(v),'REPLACE') for i,v in enumerate(x['edge'])]; z.vertex_group='描边'
if len(sys.argv[sys.argv.index('--')+1:])>2:                      # 低面备份（隐藏），方便以后改形
    lo=np.load(sys.argv[sys.argv.index('--')+3]); q=mesh('低面_备份',lo['P'],[[int(v) for v in f if v>=0] for f in lo['F']],sub=2); q.data.materials.append(mat('face')); q.hide_render=True; q.hide_set(True); q.hide_viewport=True
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out),compress=True)
