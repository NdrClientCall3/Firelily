import sys; sys.path.insert(0,'G:/Firelily_game/model3d/clothes/tools'); from lib import *
clear(); n=8; g=np.stack(np.meshgrid(np.linspace(0,.1,n),np.linspace(0,.1,n)),-1).reshape(-1,2); W=np.c_[g,0*g[:,0]]; I=np.arange(n*n).reshape(n,n); F=np.stack([I[:-1,:-1],I[:-1,1:],I[1:,1:],I[1:,:-1]],-1).reshape(-1,4)
o=mesh('a',W*1.3,F); restclip(o,W,[],10)
m=o.modifiers.new('c','CLOTH'); s=m.settings; s.effector_weights.gravity=0; m.collision_settings.use_collision=False; s.tension_stiffness=s.compression_stiffness=60; s.mass=.3; s.vertex_group_mass='钉'
for f in range(1,61):
    bpy.context.scene.frame_set(f)
    if f in(1,5,10,11,12,15,20,40,60): p=P_of(o); print(f,'宽',np.ptp(p[:,0]))
