# 把底图轮廓导成 Blender 里能读的数组：z → 外、内、前、后；手臂 s → 上下厚、前后宽
import sys; sys.path.insert(0,'steps'); import base,numpy as np
base.make(); d=np.load('底图/侧面轮廓.npz'); z=d['z']; o=np.array([base.torso_w(q) if q>=.72 else (base.leg_i(q)+base.leg_w(q))/1e3 for q in z]); i=np.array([0 if q>=.712 else base.leg_i(q)/1e3 for q in z]); s=np.arange(0,461)
np.savez('tmp_a/prof.npz',z=z,o=o,i=i,f=d['f'],b=d['b'],s=s/1e3,av=np.array([base.arm_v(q) for q in s])/1e3,ah=np.array([base.arm_h(q) for q in s])/1e3)
