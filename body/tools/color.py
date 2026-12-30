# blender -b x.blend --python color.py -- 前缀 视角,.. 倍数 [w h] ：上色渲染（自发光平涂 + 描边）
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy; from bl import *; import cams
a=sys.argv[sys.argv.index('--')+1:]; pre,vs,k=a[0],a[1],float(a[2]); bg=a[3] if len(a)>3 else 'CECECE'
sc=bpy.context.scene; setup(16); sc.render.film_transparent=False; sc.cycles.max_bounces=8; sc.cycles.transparent_max_bounces=16; sc.cycles.filter_width=1.2
sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_depth='8'; sc.view_settings.view_transform='Standard'; w=sc.world; w.use_nodes=True
l=lambda v:v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4
t=w.node_tree; t.nodes.clear(); b=t.nodes.new('ShaderNodeBackground'); o=t.nodes.new('ShaderNodeOutputWorld'); t.links.new(b.outputs[0],o.inputs[0]); b.inputs[0].default_value=[l(int(bg[i:i+2],16)/255) for i in(0,2,4)]+[1]
vl=sc.view_layers[0]; vl.use_pass_normal=vl.use_pass_position=vl.use_pass_ambient_occlusion=False; sc.render.use_persistent_data=True
for v in vs.split(','):
    c=cams.CAM[v]; y=(c['yaw']+180)%360-180                                   # 鼻影只画朝镜头一侧：yaw>=-3 看到她右侧
    for s,h in (('R',y<-20 or y>65),('L',y>=-20 or y<-65)):
        o=bpy.data.objects.get('鼻影_'+s)
        if o: o.hide_render=h
    for o in bpy.data.objects:                                  # 视线、眼形
        if o.type=='MESH' and o.data.shape_keys:
            for kb in o.data.shape_keys.key_blocks[1:]: kb.value=c.get('gaze',{}).get(kb.name,0)
    u=min(1,max(0,(abs(y)-50)/7)); al=u*u*(3-2*u)                # 远侧眼：50–57 度渐隐成皮肤
    for sd in 'LR':
        far=(sd=='L')==(y>0); q=bpy.data.objects.get('远眼遮片_'+sd)
        if not q: continue
        A=al if far else 0.; q['alpha']=A; q.update_tag(); q.hide_render=A<=0 or abs(y)>70; bpy.data.objects['远眼遮片_%s_边'%sd].hide_render=A<.999 or abs(y)>68
        for nm in ('睫毛','双眼皮','眉','虹膜','高光0','高光1','眼白影'): r=bpy.data.objects[nm+'_'+sd]; r['fade']=A; r.update_tag(); r.hide_render=A>=.999
    camera(c,*c.get('wh',(cams.W,cams.H)),c.get('k',k)); render(os.path.abspath(pre+'_'+v+'.png'))
