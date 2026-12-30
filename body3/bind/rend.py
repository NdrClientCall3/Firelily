# 出图：blender -b --factory-startup --python rend.py -- job.json 。job：[{npz, style: gray|toon|wire, views:[{out,yaw,pit,c,w,h,pp}]}]；npz 里 k 个物体 o0_P,F,m,... mats 名字表
import bpy,sys,json,math,numpy as np
from mathutils import Matrix
job=json.load(open(sys.argv[sys.argv.index('--')+1],encoding='utf8')); bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; r=sc.render; sc.view_settings.view_transform='Standard'; r.image_settings.file_format='PNG'; r.resolution_percentage=100; sc.world=bpy.data.worlds.new('w')
lin=lambda h:[(lambda q:q/12.92 if q<.04045 else ((q+.055)/1.055)**2.4)(int(h[i:i+2],16)/255) for i in(0,2,4)]+[1]
T={'skin':('FEE7D8','EDB9A7'),'face':('FEE7D8','EDB9A7'),'ear':('EDB3A1','DE9785'),'nail':('FBD5C8','E8AFA0'),'basetop':('FAFAF8','CBCEDA'),'baseshorts':('EDF1F8','B9C2D6'),'form':('F2F1EE','C6CAD6'),'chair':('DBAA78','B5814F'),'prop':('F3ECDC','D9CDB4'),'white':('FBFCFE',),'lidshade':('C9CCD8',),'iris':('5C8FC4',),'spark':('FFFFFF',),'lash':('33201E',),'crease':('8A5148',),'brow':('6E4A33',),'mline':('5E3A34',),'mouthin':('8E4640',),'noseside':('EDB9A7',),'hair':('EFD094','CDA26C'),'band':('FAFAF8','C9CDDB'),'line':('553229',),'red':('FF2020','D01010')}
GR={'basetop':(.74,.76,.80),'baseshorts':(.52,.57,.66),'chair':(.55,.50,.45),'prop':(.6,.55,.45),'lash':(.2,.2,.2),'iris':(.35,.35,.35),'mline':(.3,.3,.3),'crease':(.3,.3,.3),'brow':(.4,.4,.4),'white':(.75,.75,.75),'nail':(.80,.52,.50),'hair':(.60,.56,.48),'band':(.82,.82,.82),'red':(.9,.1,.1)}
A_=math.radians
def mats(nm,toon):
    m=bpy.data.materials.new(nm); c=GR.get(nm,(.66,.63,.61)); m.diffuse_color=(*c,1); m.use_backface_culling=nm=='line'
    if toon:
        m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N=t.nodes.new; e=N('ShaderNodeEmission'); o=N('ShaderNodeOutputMaterial'); t.links.new(e.outputs[0],o.inputs[0]); c=T.get(nm,('FEE7D8','EDB9A7'))
        if len(c)==1: e.inputs[0].default_value=lin(c[0])
        else:
            a=N('ShaderNodeAttribute'); a.attribute_name='lit'; v=N('ShaderNodeMapRange'); v.inputs[1].default_value=-.012; v.inputs[2].default_value=.012; x=N('ShaderNodeMix'); x.data_type='RGBA'; x.inputs[6].default_value=lin(c[1]); x.inputs[7].default_value=lin(c[0]); t.links.new(a.outputs['Fac'],v.inputs[0]); t.links.new(v.outputs[0],x.inputs[0]); t.links.new(x.outputs[2],e.inputs[0])
    return m
def mesh(nm,P,F,mi,ms,lit=None):
    me=bpy.data.meshes.new(nm); F=np.asarray(F); q=F[:,3]>=0; cnt=np.where(q,4,3); lv=F.ravel()[(F.ravel()>=0)]; me.vertices.add(len(P)); me.vertices.foreach_set('co',P.astype(np.float32).ravel()); me.loops.add(len(lv)); me.loops.foreach_set('vertex_index',lv.astype(np.int32)); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.r_[0,np.cumsum(cnt)[:-1]].astype(np.int32)); me.polygons.foreach_set('loop_total',cnt.astype(np.int32)); me.polygons.foreach_set('use_smooth',np.ones(len(F),bool))
    for m in ms: me.materials.append(m)
    me.polygons.foreach_set('material_index',np.asarray(mi,np.int32)); me.update(calc_edges=True)
    if lit is not None: a=me.attributes.new('lit','FLOAT','POINT'); a.data.foreach_set('value',lit.astype(np.float32))
    o=bpy.data.objects.new(nm,me); sc.collection.objects.link(o); return o
cd=bpy.data.cameras.new('c'); cam=bpy.data.objects.new('c',cd); sc.collection.objects.link(cam); sc.camera=cam; cd.type='ORTHO'; cd.clip_start=.01; cd.clip_end=30; cache={}
for j in job:
    z=np.load(j['npz']); toon=j['style']=='toon'; k=int(z['k']); names=[str(x) for x in z['mats']]; key=toon
    if key not in cache: cache[key]={}
    M=[cache[key].setdefault(n,None) or cache[key].__setitem__(n,mats(n,toon)) or cache[key][n] for n in names]
    if toon: LM=cache[key].get('line') or cache[key].setdefault('line',mats('line',True)); L=np.array(j.get('light',[-.42,-.62,.66])); L/=np.linalg.norm(L)
    made=[]
    r.film_transparent=False
    if toon: r.engine='BLENDER_EEVEE_NEXT'; sc.eevee.taa_render_samples=16; sc.world.use_nodes=True; sc.world.node_tree.nodes['Background'].inputs[0].default_value=lin('B9BEC2')
    else:
        r.engine='BLENDER_WORKBENCH'; sc.display.render_aa='8'; sh=sc.display.shading; sh.light='STUDIO'; sh.color_type='MATERIAL'; sh.show_specular_highlight=False; sh.show_cavity=j['style']=='gray'; sh.cavity_type='BOTH'; sh.cavity_ridge_factor=.3; sh.cavity_valley_factor=.9; sh.background_type='VIEWPORT'; sh.background_color=(.21,.21,.22)
    for i in range(k):
        g=lambda a:z['o%d_%s'%(i,a)] if 'o%d_%s'%(i,a) in z.files else None; P,F=g('P'),g('F'); lit=None
        if toon: pn=g('pn'); lit=np.ones(len(P)) if pn is None else pn@L+(g('sb')-.5)*2.5+.30
        made.append(mesh('b',P,F,g('m'),M,lit))
        if j['style']=='wire' and g('e') is not None:
            cu=bpy.data.curves.new('w','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.45/j['views'][0]['pp']; bl=bpy.data.materials.new('w'); bl.diffuse_color=(.02,.02,.02,1); cu.materials.append(bl)
            for a,b in g('e'): s=cu.splines.new('POLY'); s.points.add(1); s.points.foreach_set('co',[*P[a],1,*P[b],1])
            o=bpy.data.objects.new('w',cu); sc.collection.objects.link(o); made.append(o)
    for v in j['views']:
        t,p=A_(v['yaw']),A_(v['pit']); back=np.array([math.sin(t)*math.cos(p),-math.cos(t)*math.cos(p),math.sin(p)]); right=np.array([math.cos(t),math.sin(t),0]); up=np.cross(back,right); pos=np.array(v['c'])+back*4
        cam.matrix_world=Matrix([[right[a],up[a],back[a],pos[a]] for a in range(3)]+[[0,0,0,1]]); cd.ortho_scale=max(v['w'],v['h']); r.resolution_x=round(v['w']*v['pp']); r.resolution_y=round(v['h']*v['pp']); hull=[]
        if toon:
            for i in range(k):
                on='o%d_on'%i
                if on in z.files:
                    P,F=z['o%d_P'%i],z['o%d_F'%i]; w=min(max(.0016,1.7e-3*v['h']),.0035); bk=z['o%d_bk'%i] if 'o%d_bk'%i in z.files else np.ones(len(P)); Fx=np.where(F[:,3:]>=0,F[:,::-1],np.c_[F[:,2],F[:,1],F[:,0],F[:,3]]); hull.append(mesh('h',P+z[on]*w-back*(.0025*bk[:,None]),Fx,np.zeros(len(F),int),[LM]))
        r.filepath=v['out']; bpy.ops.render.render(write_still=True)
        for o in hull: d=o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(d)
    for o in made:
        d=o.data; bpy.data.objects.remove(o); (bpy.data.meshes if isinstance(d,bpy.types.Mesh) else bpy.data.curves).remove(d)
