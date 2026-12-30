# 赛璐璐上色：读 手.blend 的网格和点属性，细分两档，灯和配色照项目里身体那套
import sys; sys.path.insert(0,'G:/Firelily_game/model3d/body3/手2'); sys.path.insert(0,'G:/Firelily_game/model3d/body3/tools')
from 看手 import *
import cc,bmesh
bpy.ops.wm.open_mainfile(filepath='G:/Firelily_game/model3d/body3/手2/手.blend'); o=bpy.data.objects['手']; me=o.data
X=np.array([v.co[:] for v in me.vertices]); F=[list(p.vertices) for p in me.polygons]; mi=np.array([p.material_index for p in me.polygons]); at=lambda n:np.array([a.value for a in me.attributes[n].data]); Z=np.c_[X,at('_BL'),at('_SB')]
l=bpy.data.objects['手_细线'].data; LP=np.array([v.co[:] for v in l.vertices]); LF=[list(p.vertices) for p in l.polygons]
for _ in range(3): Z,F=cc.subdiv(F,Z)
mi=np.repeat(mi,64)
sc=scene(); sc.render.engine='BLENDER_EEVEE_NEXT'; sc.eevee.taa_render_samples=24
lin=lambda h:[(lambda q:q/12.92 if q<.04045 else ((q+.055)/1.055)**2.4)(int(h[i:i+2],16)/255) for i in(0,2,4)]+[1]
sc.world.use_nodes=True; sc.world.node_tree.nodes['Background'].inputs[0].default_value=lin('C3C9CE')
def toon(n,lit,dark=None,bl=None,cull=False):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N=t.nodes.new; e=N('ShaderNodeEmission'); u=N('ShaderNodeOutputMaterial'); t.links.new(e.outputs[0],u.inputs[0]); m.use_backface_culling=cull
    if not dark: e.inputs[0].default_value=lin(lit); return m
    def mix(f,a,b):
        x=N('ShaderNodeMix'); x.data_type='RGBA'; t.links.new(f,x.inputs[0]); 
        for i,q in((6,a),(7,b)): 
            if isinstance(q,str): x.inputs[i].default_value=lin(q)
            else: t.links.new(q,x.inputs[i])
        return x.outputs[2]
    a=N('ShaderNodeAttribute'); a.attribute_name='lit'; s=N('ShaderNodeMapRange'); s.inputs[1].default_value=-.015; s.inputs[2].default_value=.015; t.links.new(a.outputs['Fac'],s.inputs[0]); b=N('ShaderNodeAttribute'); b.attribute_name='bl'
    t.links.new(mix(s.outputs[0],mix(b.outputs['Fac'],dark,'E2A08F'),mix(b.outputs['Fac'],lit,'FBB9AE')),e.inputs[0]); return m
def put(P,G,m,attrs={},idx=None):
    ob=mesh(sc,'x',P*1000,G,m,idx=idx); 
    for k,v in attrs.items(): ob.data.attributes.new(k,'FLOAT','POINT').data.foreach_set('value',np.asarray(v,np.float32))
    return ob
SK,NL,LN,OL=toon('sk','FEE7D8','EDB9A7'),toon('nl','FBD5C8','E8AFA0'),toon('ln','A5695C'),toon('ol','553229',cull=True)
P=Z[:,:3]; Fa=np.array(F); fn=np.cross(P[Fa[:,2]]-P[Fa[:,0]],P[Fa[:,3]]-P[Fa[:,1]]); Nn=np.zeros_like(P); [np.add.at(Nn,Fa[:,i],fn) for i in range(4)]; Nn/=np.linalg.norm(Nn,axis=1,keepdims=True)+1e-12
# 只给明暗用的法线揉平一点，明暗块干净
E=np.unique(np.sort(np.r_[Fa[:,[0,1]],Fa[:,[1,2]],Fa[:,[2,3]],Fa[:,[3,0]]],1),axis=0); val=np.bincount(E.ravel(),minlength=len(P)); Ns=Nn.copy()
for _ in range(60): c=np.zeros_like(Ns); np.add.at(c,E[:,0],Ns[E[:,1]]); np.add.at(c,E[:,1],Ns[E[:,0]]); Ns=Ns*.5+.5*c/val[:,None]
Ns/=np.linalg.norm(Ns,axis=1,keepdims=True); skin=np.zeros(len(P),bool); skin[np.unique(Fa[mi==0])]=True
V=['背','掌','拇侧','背半','掌半','背半小','尖上','虎口']; I=[]; c=(P.min(0)+P.max(0))/2*1000
for v in V:
    b,u=VW[v]; b=np.array(b,float); b/=np.linalg.norm(b); u=np.array(u,float); u-=b*(u@b); u/=np.linalg.norm(u); rt=np.cross(u,b); L=-.45*rt+.62*u+.62*b; L/=np.linalg.norm(L)
    a=put(P,F,[SK,NL],{'lit':Ns@L+(Z[:,4]-.5)*2.5+.22,'bl':Z[:,3]},mi); h=put(P+Nn*np.where(skin,.00036,-.0003)[:,None]-b*.0007,[f[::-1] for f in F],OL); q=put(LP,LF,LN)
    I+=shoot(sc,[v],c,150,560,660,'tmp/u',save=False)
    for x in(a,h,q): bpy.data.objects.remove(x)
img.save('tmp/色.png',np.concatenate([np.concatenate(I[:4],1),np.concatenate(I[4:],1)],0))
