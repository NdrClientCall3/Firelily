# 代用短袖短裤（外扩 8 毫米，只为看效果，不进成品）穿在成品上，和原图并排用
import sys; sys.path.insert(0,'G:/Firelily_game/model3d/body2/steps'); src=open('G:/Firelily_game/model3d/body2/steps/Dtoon.py',encoding='utf8').read()
from withhead import *
bf,tag=sys.argv[sys.argv.index('--')+1:][:2]; hf=bf.replace('身体_未绑定','头_收脖'); bpy.ops.wm.open_mainfile(filepath=bf); sc=bpy.context.scene; B=bpy.data.objects['身体']; B.hide_render=False; L=[]
def add(f,ok):
    with bpy.data.libraries.load(f) as (s,t): t.objects=[n for n in s.objects if ok(n)]
    for o in t.objects:
        if o.type=='MESH' and not o.hide_render: o.name='keep_'+o.name; sc.collection.objects.link(o); L.append(o)
add(hf,lambda n:not any(k in n for k in SKIP) and '备份' not in n); add(MD+'hair/火莉莉_头发.blend',lambda n:any(n.startswith(k) for k in('鬓','衬底','碎','短发','头带','后','刘海')))
e=B.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); X=np.array([v.co[:] for v in e.vertices]); N=np.array([v.normal[:] for v in e.vertices]); PF=[(tuple(p.vertices),p.material_index) for p in e.polygons]
def cloth(n,ok,d,drop=0):
    F=[f for f,m in PF if ok(X[list(f)].mean(0),m)]; u=sorted({i for f in F for i in f}); ix={i:k for k,i in enumerate(u)}; V=X[u].copy(); Nn=N[u].copy(); nb={k:set() for k in range(len(u))}
    for f in F:
        for a,c in zip(f,f[1:]+f[:1]): nb[ix[a]].add(ix[c]); nb[ix[c]].add(ix[a])
    for _ in range(12): Nn=np.array([Nn[k]*.4+np.mean([Nn[q] for q in nb[k]],0)*.6 for k in range(len(u))]); Nn/=np.linalg.norm(Nn,axis=1,keepdims=True)
    V+=Nn*d
    for _ in range(3): V=np.array([V[k]*.6+np.mean([V[q] for q in nb[k]],0)*.4 for k in range(len(u))])
    me=bpy.data.meshes.new(n); me.from_pydata(V.tolist(),[],[[ix[i] for i in f] for f in F]); me.polygons.foreach_set('use_smooth',np.ones(len(F),bool)); mt=bpy.data.materials.new(n); me.materials.append(mt); o=bpy.data.objects.new(n,me); sc.collection.objects.link(o); s=o.modifiers.new('厚','SOLIDIFY'); s.thickness=.0012; s.offset=-1; return o
sh=cloth('shirt',lambda c,m:(m==0 and c[2]>.835) or (m==1 and abs(c[0])>.09 and c[2]>1.045),.008); pt=cloth('shorts',lambda c,m:.615<c[2]<.875 and m==0,.0065)
exec(src[src.index("lin=lambda"):src.index("C={'form'")]); C=eval(src[src.index("C={'form'")+2:src.index("for m in bpy.data.materials: mat")]); C.update(shirt=('FAFAF8','C6CEE4'),shorts=('8FA3C8','6C7FA8'))
for m in bpy.data.materials: mat(m,*C.get(m.name.split('.')[0],('EFCF97','C99E6D')))
exec(src[src.index("ln=bpy.data.materials.new"):src.index("S=[edge(B")]); S=[edge(o,.0014) for o in(B,sh,pt)]+[edge(o,.0014) for o in L if o.name[5:].startswith(('头','鬓','后','刘海','短发','碎'))]
exec(src[src.index("r=sc.render"):src.index("c=(0,-.01,.80)")]); r.film_transparent=False
V={'03':(192,3,(0,-.01,.80),.98,1.66,700),'02':(-8,2,(0,0,1.28),.70,.68,1400),'04':(-38,8,(0,0,1.18),.80,.90,1000),'侧':(90,0,(0,-.01,.80),.62,1.66,700)}
for n,(yaw,pit,c0,wd,h,pp) in V.items():
    for s in S: s.thickness=1.35/pp
    t,p=math.radians(yaw),math.radians(pit); back=np.array([math.sin(t)*math.cos(p),-math.cos(t)*math.cos(p),math.sin(p)]); right=np.array([math.cos(t),math.sin(t),0]); up=np.cross(back,right); cd=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',cd); sc.collection.objects.link(o); cd.type='ORTHO'; cd.ortho_scale=max(wd,h); cd.clip_start=.01; o.matrix_world=Matrix([[right[j],up[j],back[j],c0[j]+back[j]*3] for j in range(3)]+[[0,0,0,1]]); sc.camera=o
    sun.matrix_world=Vector(back*.60-right*.62+up*.50).to_track_quat('Z','Y').to_matrix().to_4x4(); r.resolution_x=round(wd*pp); r.resolution_y=round(h*pp); r.resolution_percentage=100; r.filepath=TMP+'Fc_%s_%s.png'%(tag,n); bpy.ops.render.render(write_still=True)
