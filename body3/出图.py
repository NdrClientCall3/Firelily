# 从成品文件出交付图：A 剪影、B 灰模（代用短袖短裤）、C 线框、D 胳膊腿近景
import sys; sys.path.insert(0,'G:/Firelily_game/model3d/body3/tools')
from ops import *
import img
bpy.ops.wm.open_mainfile(filepath=R3+'火莉莉_身体_未绑定.blend'); sc=bpy.context.scene; dg=bpy.context.evaluated_depsgraph_get()
o=bpy.data.objects['头身']; MD={x.type:x for x in o.modifiers}; MD['SUBSURF'].levels=0; dg.update(); P0,F0=(lambda e:(np.array([v.co[:] for v in e.data.vertices]),[list(p.vertices) for p in e.data.polygons]))(o.evaluated_get(dg))
MD['SUBSURF'].levels=2; dg.update(); ev=o.evaluated_get(dg); P,F,M_=np.array([v.co[:] for v in ev.data.vertices]),[list(p.vertices) for p in ev.data.polygons],[p.material_index for p in ev.data.polygons]
N=np.array([v.normal[:] for v in ev.data.vertices]); Pt=P*1000
# 代用衣服：身体外扩 8 毫米的一层
S=np.array([90,8,1194.]); D=np.array([math.cos(math.radians(62)),0,-math.sin(math.radians(62))]); A=Pt*[1,1,1]; A[:,0]=np.abs(A[:,0]); r=A-S; t=r@D; dd=np.linalg.norm(r-t[:,None]*D,axis=1); arm=(dd<58)&(t>25)&(A[:,0]>84-(1194-A[:,2])*-.05)
hand=(t>300)&(A[:,0]>150); top=(A[:,2]<1236)&(A[:,2]>930)&~hand&~(arm&(t>150)); sh=(A[:,2]<985)&(A[:,2]>640)&~hand&~(arm&(t>150)&(A[:,0]>128))
def sub(mask,off,relax=6):
    k=np.cumsum(mask)-1; G=[[int(k[i]) for i in f] for f in F if mask[f].all()]; Q=P[mask]+N[mask]*off; E=np.array(sorted({tuple(sorted(e)) for f in G for e in zip(f,f[1:]+f[:1])}))
    n=np.zeros(len(Q)); np.add.at(n,E[:,0],1); np.add.at(n,E[:,1],1)
    for _ in range(relax): c=np.zeros_like(Q); np.add.at(c,E[:,0],Q[E[:,1]]); np.add.at(c,E[:,1],Q[E[:,0]]); Q=Q*.5+.5*c/np.maximum(n,1)[:,None]
    return Q,G
CL=[('衣',*sub(top,.0085),(.86,.88,.92)),('裤',*sub(sh,.008),(.50,.56,.68))]
hair=[]
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.world=bpy.data.worlds.new('w')
def mat(n,c): q=bpy.data.materials.get(n) or bpy.data.materials.new(n); q.diffuse_color=(*c,1); return q
def mk(n,Q,G,c): me=bpy.data.meshes.new(n); me.from_pydata(np.asarray(Q).tolist(),[],G); me.materials.append(mat(n,c)); me.polygons.foreach_set('use_smooth',np.ones(len(G),bool)); me.update(); x=bpy.data.objects.new(n,me); sc.collection.objects.link(x); return x
body=mk('body',P,F,(.70,.70,.70)); cl=[mk(*c) for c in CL]
def armcut():
    from mathutils.kdtree import KDTree
    a=json.load(open('steps/04T.json'))['P']; b_=json.load(open('steps/04.json'))['P']; kd=KDTree(len(b_)); [kd.insert(p,i) for i,p in enumerate(b_)]; kd.balance()
    ma=np.array([p[0]>30 and p[2]>500 and a[kd.find(p)[1]][0]>132 for p in Pt])
    # 只留最大的一块
    G=[f for f in F if ma[f].all()]; par=list(range(len(P)))
    def fd(x):
        while par[x]!=x: par[x]=par[par[x]]; x=par[x]
        return x
    for f in G:
        for i in f[1:]: par[fd(i)]=fd(f[0])
    from collections import Counter
    C=Counter(fd(f[0]) for f in G); k=C.most_common(1)[0][0]; return [f for f in G if fd(f[0])==k]
def comp(G): u=sorted({i for f in G for i in f}); k={v:i for i,v in enumerate(u)}; return P[u],[[k[i] for i in f] for f in G]
Ag=comp(armcut()); Lg=comp([f for f in F if all(Pt[i,2]<700 and 0<Pt[i,0]<140 for i in f)]); aobj=mk('arm',*Ag,(.70,.70,.70)); lobj=mk('leg',*Lg,(.70,.70,.70))
E=sorted({tuple(sorted(e)) for f in F0 for e in zip(f,f[1:]+f[:1])}); cu=bpy.data.curves.new('w','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.00045; cu.bevel_resolution=0
Pw=P0
for a,b in E: s=cu.splines.new('POLY'); s.points.add(1); s.points.foreach_set('co',[*Pw[a],1,*Pw[b],1])
cu.materials.append(mat('l',(.03,.03,.03))); wire=bpy.data.objects.new('w',cu); sc.collection.objects.link(wire); wb=mk('wb',P0,F0,(.70,.70,.70))
rd=sc.render; rd.engine='BLENDER_WORKBENCH'; rd.image_settings.file_format='PNG'; sc.view_settings.view_transform='Standard'; sc.display.render_aa='16'; sd=sc.display.shading; sd.background_type='VIEWPORT'; sd.color_type='MATERIAL'; sd.show_specular_highlight=False
allo=[body,*cl,aobj,lobj,wire,wb]
def cap(objs,views,out,W,H,w,style):
    for x in allo: x.hide_render=x not in objs
    fs=[]; sd.light='FLAT'; sd.color_type='VERTEX' if style=='灰' else 'MATERIAL'; sd.background_color=(1,1,1) if style=='影' else (.25,.25,.26)
    sc.world.color=sd.background_color
    if style=='线': sd.light='STUDIO'
    if style=='影': 
        for x in objs: x.data.materials[0].diffuse_color=(0,0,0,1)
    for k,(v,c) in enumerate(views):
        yaw,pit=VIEW[v] if isinstance(v,str) else v; y,p=math.radians(yaw),math.radians(pit); back=np.array([math.sin(y)*math.cos(p),-math.cos(y)*math.cos(p),math.sin(p)]); right=np.array([math.cos(y),math.sin(y),0]); up=np.cross(back,right)
        if style=='灰':
            L=right*-.74+up*.50+back*.45; L/=np.linalg.norm(L)
            for ob in objs:
                me=ob.data; n=np.empty(len(me.vertices)*3); me.vertex_normals.foreach_get('vector',n); l=n.reshape(-1,3)@L; b0=np.array(me.materials[0].diffuse_color[:3]); q=np.clip(l*.5+.5,0,1)**1.9; a=me.color_attributes.get('L') or me.color_attributes.new('L','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.c_[b0*(.10+1.05*q)[:,None],np.ones(len(q))].ravel()); me.color_attributes.active_color=a; me.attributes.render_color_index=0
        cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); cam.type='ORTHO'; cam.ortho_scale=w/1000*max(1,H/W); pos=np.array(c)/1000+back*5; co.matrix_world=Matrix([[right[i],up[i],back[i],pos[i]] for i in range(3)]+[[0,0,0,1]]); sc.camera=co
        rd.resolution_x=W; rd.resolution_y=H; f=os.path.abspath(f'{out}_{k}.png'); rd.filepath=f; bpy.ops.render.render(write_still=True); fs.append(f)
    img.save(os.path.abspath(out+'.png'),np.concatenate([img.load(f) for f in fs],1)); [os.remove(f) for f in fs]
C=(0,-15,785); V5=[(v,C) for v in ('正','半侧','侧','背半侧','背')]
cap([wb,wire],V5,'tmp/线框',620,1320,770,'线')
cap([body,*cl],V5,'tmp/灰模',620,1320,770,'灰')
ac=(215,-8,960); cap([aobj],[(v,ac) for v in ('正','侧','背',(-90,0))],'tmp/臂',480,1000,300,'灰'); lc=(66,-10,345); cap([lobj],[(v,lc) for v in ('正','侧','背',(-90,0))],'tmp/腿',480,1000,350,'灰')
cap([body,*cl],[((20,45),(0,0,1150)),((160,35),(0,0,1100)),((60,5),(40,0,1130))],'tmp/俯',820,700,480,'灰')
cap([body],V5,'tmp/剪影',620,1320,770,'影')
