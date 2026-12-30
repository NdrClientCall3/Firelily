# 把头、头发、身体拼成一份只供查看的 blend
import bpy,sys
M='G:/Firelily_game/model3d/'; bpy.ops.wm.read_factory_settings(use_empty=False)
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
sc=bpy.context.scene
def col(n):
    c=bpy.data.collections.new(n); sc.collection.children.link(c); return c
def take(path,name,keep):
    with bpy.data.libraries.load(path) as (a,b): b.objects=[n for n in a.objects if keep(n)]
    c=col(name); [c.objects.link(o) for o in b.objects if o]; return b.objects
take(M+'head/火莉莉_头.blend','头',lambda n: not n.startswith(('低面','远眼')))
with bpy.data.libraries.load(M+'hair/火莉莉_头发.blend') as (a,b): b.collections=['头发']
H=b.collections[0]; sc.collection.children.link(H)
B=take(M+'body/火莉莉_素体.blend','身体',lambda n:n in('素体','膝后线','骨架'))
for o in bpy.data.objects:
    if o.type=='ARMATURE': o.hide_set(True) if o.name in bpy.context.view_layer.objects else None
    if o.type=='MESH':
        for m in o.modifiers:
            if m.type=='SUBSURF': m.levels=max(m.levels,1)
# 灯和两段式上色，视图里直接是动画效果
L=bpy.data.objects.new('主光',bpy.data.lights.new('主光','SUN')); sc.collection.objects.link(L); L.rotation_euler=(.95,0,-.5); L.data.energy=3.2; L.data.angle=0
w=sc.world or bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; bg=[n for n in w.node_tree.nodes if n.type=='BACKGROUND'][0]; bg.inputs[0].default_value=(.9,.89,.88,1); bg.inputs[0].default_value=(.62,.64,.68,1)
wt=w.node_tree; lp=wt.nodes.new('ShaderNodeLightPath'); wt.links.new(lp.outputs['Is Camera Ray'],bg.inputs[1]); L.data.use_shadow=False
lin=lambda h:tuple(((c/12.92) if c<=.04045 else ((c+.055)/1.055)**2.4) for c in (int(h[i:i+2],16)/255 for i in (0,2,4)))+(1,)
def toon(m,lit,dark):
    m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N=t.nodes.new; o=N('ShaderNodeOutputMaterial'); e=N('ShaderNodeEmission'); d=N('ShaderNodeBsdfDiffuse'); r=N('ShaderNodeShaderToRGB'); c=N('ShaderNodeValToRGB'); c.color_ramp.interpolation='CONSTANT'; c.color_ramp.elements[0].color=lin(dark); c.color_ramp.elements[1].color=lin(lit); c.color_ramp.elements[1].position=.12
    t.links.new(d.outputs[0],r.inputs[0]); t.links.new(r.outputs[0],c.inputs[0]); t.links.new(c.outputs[0],e.inputs[0]); t.links.new(e.outputs[0],o.inputs[0])
T=dict(skin=('FEE7D8','EDB9A7'),basetop=('FAFAF8','C9CDDB'),baseshorts=('F4F4F6','C6CADA'),hair=('EFD094','CDA26C'),band=('FAFAF8','C9CDDB'),mline=('5E3A34','5E3A34'))
line=bpy.data.materials.new('描边'); toon(line,'4B3026','4B3026'); line.use_backface_culling=True
for o in list(bpy.data.objects):
    if o.type!='MESH' or (o.name not in ('素体','膝后线') and H not in o.users_collection): continue
    for m in o.data.materials:
        k=m.name.split('.')[0] if m else ''
        if k in T and not m.get('ok'): toon(m,*T[k]); m['ok']=1
    if o.name!='膝后线':
        o.data.materials.append(line); s_=o.modifiers.new('描边','SOLIDIFY'); s_.thickness=.0016; s_.offset=1; s_.use_flip_normals=True; s_.use_rim=False; s_.material_offset=99
sc.view_settings.view_transform='Standard'; sc.render.engine='BLENDER_EEVEE_NEXT'
from mathutils import Euler,Vector
for s in bpy.data.screens:
    for a in s.areas:
        if a.type=='VIEW_3D':
            for sp in a.spaces:
                if sp.type=='VIEW_3D':
                    sp.shading.type='RENDERED'; sp.overlay.show_floor=True; sp.clip_start=.01; r=sp.region_3d
                    if r: r.view_perspective='PERSP'; r.view_location=Vector((0,0,.82)); r.view_distance=3.2; r.view_rotation=Euler((1.5,0,-.45)).to_quaternion()
print('N',len(bpy.data.objects)); bpy.ops.wm.save_as_mainfile(filepath=M+'查看/火莉莉_查看.blend')
sc.render.resolution_x=700; sc.render.resolution_y=1000; cam=bpy.data.objects.new('相机',bpy.data.cameras.new('相机')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.lens=70; cam.rotation_euler=(1.5,0,-.45); cam.location=Vector((0,0,.82))+cam.rotation_euler.to_matrix()@Vector((0,0,4.4)); sc.render.image_settings.file_format='PNG'; sc.render.film_transparent=False; sc.render.filepath='D:/文件/claude_temp/claude/s/993702849128/scratchpad/cmp/view.png'; bpy.ops.render.render(write_still=True)
