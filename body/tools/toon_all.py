# blender -b ../hair/火莉莉_头发.blend --python tools/toon_all.py -- 前缀 每米像素 线宽(米) "名:yaw:pit:cx:cy:cz:w:h" ... ：头、头发用头发那边的上色，身体接上去
import sys,os; TB=os.path.dirname(os.path.abspath(__file__)); HT=os.path.join(TB,'..','..','hair','tools'); A=sys.argv[sys.argv.index('--')+1:]
os.chdir(os.path.join(TB,'..','..','hair')); sys.dont_write_bytecode=True
src=open(os.path.join(HT,'toon.py'),encoding='utf8').read().split('for v in vs.split')[0]; sys.argv=['x','--','x','x','1','1','E6E6E6']; __file__=os.path.join(HT,'toon.py'); sys.path.insert(0,HT); exec(compile(src,__file__,'exec'))
import bpy,numpy as np,math; from mathutils import Matrix
os.chdir(os.path.join(TB,'..')); pre,pp,lwm=A[0],float(A[1]),float(A[2])
with bpy.data.libraries.load(os.environ.get('BODY') or os.path.join(TB,'..','火莉莉_素体.blend')) as (s,t): t.objects=['素体_正式','膝后线']
bo=t.objects[0]
for q_ in t.objects: q_.parent=None; [q_.modifiers.remove(m) for m in list(q_.modifiers) if m.type=='ARMATURE']
sc.collection.objects.link(t.objects[1])
n=N(t.objects[1].data.materials[0]); n.out(n.mix(0.,rgb('7A4A35'),rgb('7A4A35')))
bo.data.update(); bo.hide_render=False; bo.hide_viewport=False; sc.collection.objects.link(bo)
def bodymat(m,lit,dark,thr=.12):
    n=N(m); d,dn=n.dot(n.at('_PN','Vector'),(0,0,1)); DY['L'].append(dn); sb=n.m('MULTIPLY',n.m('SUBTRACT',n.at('_SB'),.5),1.6); 
    f=n.step(n.m('ADD',d,sb),thr,.012); n.out(n.mix(f,rgb(dark),rgb(lit)))
if os.environ.get('TPOSE'):                                     # 摆好姿势的点、代理法线、描边方向（tools/seat.py 写）
    pz=np.load(os.environ['TPOSE']); bo.shape_key_clear() if bo.data.shape_keys else None; bo.data.vertices.foreach_set('co',pz['P'].ravel().astype(np.float32)); bo.data.attributes['_PN'].data.foreach_set('vector',pz['PN'].ravel().astype(np.float32)); bo.data.attributes['_ON'].data.foreach_set('vector',pz['ON'].ravel().astype(np.float32)); bo.data.update(); t.objects[1].data.vertices.foreach_set('co',pz['K'].ravel().astype(np.float32)); t.objects[1].data.update()
by={m.name.split('.')[0]:m for m in bo.data.materials}; bodymat(by['skin'],'FCE6D6','EFB6A2',.05); bodymat(by['basetop'],'FAFAF8','C6CEE4',.02); bodymat(by['baseshorts'],'F4F4F6','BEC7DE',.02)
# 描边壳：沿 _ON 外推、翻面
me=bo.data; nv=len(me.vertices); co=np.zeros(nv*3); me.vertices.foreach_get('co',co); on=np.zeros(nv*3); me.attributes['_ON'].data.foreach_get('vector',on); on=on.reshape(-1,3)
no=np.zeros(nv*3); me.vertices.foreach_get('normal',no); no=no.reshape(-1,3); tk=np.linalg.norm(on,axis=1,keepdims=True); hm=me.copy(); hm.shape_key_clear() if hasattr(hm,'shape_key_clear') else None; hu=bpy.data.objects.new('身体线',hm); sc.collection.objects.link(hu)
if hm.shape_keys: hu.shape_key_clear()
hm.vertices.foreach_set('co',(co.reshape(-1,3)+on*lwm-no*.0009*np.clip(1-tk/.25,0,1)).ravel()); hm.materials.clear(); hm.materials.append(ol); hm.flip_normals(); hm.update()
g=hu.vertex_groups if False else None
msk=hu.modifiers.new('m','MASK'); [hu.vertex_groups.new(name=x.name) for x in bo.vertex_groups]; msk.vertex_group='隐藏_10'; msk.invert_vertex_group=True
for v in A[3:]:
    q=v.split(':'); nm=q[0]; yaw,pit,cx,cy,cz,w,h=map(float,q[1:8]); t,p=math.radians(yaw),math.radians(pit); b=np.array([math.sin(t)*math.cos(p),-math.cos(t)*math.cos(p),math.sin(p)]); r=np.array([math.cos(t),math.sin(t),0]); u=np.cross(b,r)
    for m in SOL: m.strength=-lwm
    for _,m in heads: m.strength=abs(m.strength)/m.strength*lwm if m.strength else lwm
    L=r*-.42+u*.62+b*.66; L/=np.linalg.norm(L)
    for x in DY['L']: x.inputs[1].default_value=L
    for x in DY['U']: x.inputs[1].default_value=u
    for x in DY['R']: x.inputs[1].default_value=r
    y=(-yaw+180)%360-180
    for s_,hh in(('R',y<-20 or y>65),('L',y>=-20 or y<-65)):
        o=bpy.data.objects.get('鼻影_'+s_)
        if o: o.hide_render=hh
    for o in [o for o in bpy.data.objects if o.type=='CAMERA']: bpy.data.objects.remove(o)
    c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); sc.collection.objects.link(o); c.type='ORTHO'; c.ortho_scale=max(w,h); c.clip_start=.01; c.clip_end=20; ps=np.array([cx,cy,cz])+b*5; o.matrix_world=Matrix([[r[i],u[i],b[i],ps[i]] for i in range(3)]+[[0,0,0,1]]); sc.camera=o
    sc.render.resolution_x=round(w*pp/2)*2; sc.render.resolution_y=round(h*pp/2)*2; sc.render.resolution_percentage=100; bl.render(os.path.abspath(pre+nm+'.png'))
