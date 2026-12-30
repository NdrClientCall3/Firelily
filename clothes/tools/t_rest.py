import sys; sys.path.insert(0,'G:/Firelily_game/model3d/clothes/tools'); from lib import *
for mode in range(4):
    clear(); n=8; g=np.stack(np.meshgrid(np.linspace(0,.1,n),np.linspace(0,.1,n)),-1).reshape(-1,2); W=np.c_[g,0*g[:,0]]; I=np.arange(n*n).reshape(n,n); F=np.stack([I[:-1,:-1],I[:-1,1:],I[1:,1:],I[1:,:-1]],-1).reshape(-1,4)
    o=mesh('a',W,F); o.shape_key_add(name='起始'); k=o.shape_key_add(name='rest'); k.data.foreach_set('co',(W*1.3).ravel().astype('f')); k.value=0; o.data.update()
    if mode==1: q=o.modifiers.new('t','TRIANGULATE'); q.min_vertices=99
    m=o.modifiers.new('c','CLOTH'); s=m.settings; s.effector_weights.gravity=0; m.collision_settings.use_collision=False; s.tension_stiffness=s.compression_stiffness=60; s.mass=.3
    if mode in(0,1): s.rest_shape_key=k
    if mode==1: o.update_tag(); bpy.context.view_layer.update()
    if mode==2: s.use_dynamic_mesh=True; k.value=1; k.keyframe_insert('value',frame=2); k.value=0; k.keyframe_insert('value',frame=1)
    if mode==3: o.active_shape_key_index=0; s.rest_shape_key=o.data.shape_keys.key_blocks['rest']; o.shape_key_add(name='x')
    print(mode,s.rest_shape_key)
    for f in range(1,41): bpy.context.scene.frame_set(f)
    p=P_of(o); print(mode,'宽',np.ptp(p[:,0]))
