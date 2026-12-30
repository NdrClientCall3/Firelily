# 上色加描边（看效果用；正式的在网页里算）：颜色取自原图 02、03
import bpy,numpy as np
from mathutils import Vector
def lin(c): return tuple(((x/255+.055)/1.055)**2.4 if x>10 else x/255/12.92 for x in c)
PAL=dict(white=((250,250,246),(200,207,221)),skin=((254,232,214),(240,184,164)),hair=((239,207,151),(201,158,109)),bow=((91,127,187),(66,97,158)),bowin=((70,102,162),(56,84,142)),shoe=((250,250,248),(203,208,220)),metal=((214,196,150),(160,138,98)))
LINE=(74,52,44); BLUE=(88,126,188)
def mat(kind,stripe=False,th=.42,pn=False,sb=False,calc=False,vc=False):
    k='t_'+kind+('s' if stripe else '')+('p' if pn else '')+('b' if sb else '')+('c' if calc else '')+('v' if vc else ''); m=bpy.data.materials.get(k)
    if m: return m
    m=bpy.data.materials.new(k); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N=t.nodes.new; L=t.links.new
    d=N('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value=(1,1,1,1); s=N('ShaderNodeShaderToRGB'); L(d.outputs[0],s.inputs[0]); r=N('ShaderNodeValToRGB'); r.color_ramp.interpolation='LINEAR'; e=r.color_ramp.elements; e[0].position=th-.012; e[1].position=th+.012
    e[0].color=(0,0,0,1); e[1].color=(1,1,1,1); 
    src=s.outputs[0]
    if pn: q=N('ShaderNodeAttribute'); q.attribute_name='pn'; nz=N('ShaderNodeVectorMath'); nz.operation='NORMALIZE'; L(q.outputs[1],nz.inputs[0]); L(nz.outputs[0],d.inputs['Normal'])
    if calc:           # 只由代理法线和灯向决定，不接投影：影子的形状全在 _PN 和画死的影片里（和网页里一样算）
        q=N('ShaderNodeAttribute'); q.attribute_name='pn'; nz=N('ShaderNodeVectorMath'); nz.operation='NORMALIZE'; L(q.outputs[1],nz.inputs[0]); ld=N('ShaderNodeCombineXYZ'); ld.name='LDIR'; dt=N('ShaderNodeVectorMath'); dt.operation='DOT_PRODUCT'; L(nz.outputs[0],dt.inputs[0]); L(ld.outputs[0],dt.inputs[1]); src=dt.outputs['Value']
    if sb: q=N('ShaderNodeAttribute'); q.attribute_name='sb'; mm=N('ShaderNodeMath'); mm.operation='SUBTRACT'; bw=N('ShaderNodeRGBToBW'); L(src,bw.inputs[0]) if not calc else None; L(src if calc else bw.outputs[0],mm.inputs[0]); L(q.outputs[2],mm.inputs[1]); src=mm.outputs[0]
    L(src,r.inputs[0]); x=N('ShaderNodeMix'); x.data_type='RGBA'; a,b=PAL[kind]; x.inputs[6].default_value=(*lin(b),1); x.inputs[7].default_value=(*lin(a),1); L(r.outputs[0],x.inputs[0]); col=x.outputs[2]
    if stripe:       # 领边蓝线：顶点存离外缘的距离（毫米），着色时按距离切出一条，边沿利落
        q=N('ShaderNodeAttribute'); q.attribute_name='edge'; lo=N('ShaderNodeMath'); lo.operation='GREATER_THAN'; lo.inputs[1].default_value=stripe[0]; hi=N('ShaderNodeMath'); hi.operation='LESS_THAN'; hi.inputs[1].default_value=stripe[1]; L(q.outputs[2],lo.inputs[0]); L(q.outputs[2],hi.inputs[0]); an=N('ShaderNodeMath'); an.operation='MULTIPLY'; L(lo.outputs[0],an.inputs[0]); L(hi.outputs[0],an.inputs[1])
        y=N('ShaderNodeMix'); y.data_type='RGBA'; z=N('ShaderNodeMix'); z.data_type='RGBA'; z.inputs[6].default_value=(*lin((66,98,160)),1); z.inputs[7].default_value=(*lin(BLUE),1); L(r.outputs[0],z.inputs[0]); L(an.outputs[0],y.inputs[0]); L(col,y.inputs[6]); L(z.outputs[2],y.inputs[7]); col=y.outputs[2]
    if vc:           # 颜色属性 Col 乘上去（鞋底、跟的暖色）
        q=N('ShaderNodeVertexColor'); q.layer_name='Col'; y=N('ShaderNodeMix'); y.data_type='RGBA'; y.blend_type='MULTIPLY'; y.inputs[0].default_value=1; L(col,y.inputs[6]); L(q.outputs[0],y.inputs[7]); col=y.outputs[2]
    em=N('ShaderNodeEmission'); L(col,em.inputs[0]); o=N('ShaderNodeOutputMaterial'); L(em.outputs[0],o.inputs[0]); return m
def inner(kind):
    k='in_'+kind; m=bpy.data.materials.get(k)
    if m: return m
    m=bpy.data.materials.new(k); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); e=t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(*lin(PAL[kind][1]),1); o=t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(e.outputs[0],o.inputs[0]); return m
FLAT=dict(brow=(150,112,72),lash=(62,42,36),mline=(120,72,60),crease=(168,112,88),white=(250,250,250),iris=(74,126,190),spark=(255,255,255),lidshade=(214,220,232),noseside=(240,184,164),ear=(240,196,176),pupil=(38,58,104))
# 头、头发、头带在预览里只给平涂亮色，不分明暗（真实法线分明暗会在嘴和下巴出碎影）。正式的脸看网页渲染
FLAT.update({'亮_'+k:v[0] for k,v in PAL.items()})
def flat(c):
    k='f_'+c; m=bpy.data.materials.get(k)
    if m: return m
    m=bpy.data.materials.new(k); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); e=t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(*lin(FLAT.get(c,(120,80,70))),1); o=t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(e.outputs[0],o.inputs[0]); return m
def line_mat(cull=True):
    m=bpy.data.materials.get('t_line'+('' if cull else '2'))
    if m: return m
    m=bpy.data.materials.new('t_line'+('' if cull else '2')); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); e=t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(*lin(LINE),1); o=t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(e.outputs[0],o.inputs[0]); m.use_backface_culling=cull; m.use_backface_culling_shadow=cull; return m
def outline(o,w=.0011):
    """反向外壳：看得见的只有背面"""
    o.data.materials.append(line_mat()); m=o.modifiers.new('描边','SOLIDIFY'); m.thickness=w; m.offset=1; m.use_flip_normals=True; m.use_rim=False; m.material_offset=len(o.data.materials)-1; m.use_quality_normals=True
def setup(key=(-.55,.75,1)):
    sc=bpy.context.scene; sc.render.engine='BLENDER_EEVEE_NEXT'; sc.eevee.taa_render_samples=32; sc.view_settings.view_transform='Standard'; sc.render.image_settings.file_format='PNG'
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background']; bg.inputs[0].default_value=(*lin((206,210,216)),1); lp=w.node_tree.nodes.new('ShaderNodeLightPath'); w.node_tree.links.new(lp.outputs[0],bg.inputs[1])
    l=bpy.data.lights.new('key','SUN'); l.energy=np.pi; l.angle=.01; l.use_shadow=True; o=bpy.data.objects.new('key',l); sc.collection.objects.link(o)
