# 看模拟结果：blender -b -P see.py -- 名字 [键 P/mid/early]
import sys; sys.path.insert(0,'G:/Firelily_game/model3d/clothes/tools'); from lib import *
a=args(); n=a[0]; key=a[1] if len(a)>1 else 'P'; clear(); body((1,)if key=='P' else ()); 
if key=='P': ctx()
d=np.load(R+f'tmp/{n}.npz'); P=d[key].copy(); S=d['S']
if key=='P': q=np.load(R+f'tmp/{n}_m.npz'); P,F=q['P'],q['F']
else: F=d['F']
o=mesh('上衣',P,F); 
if key=='P': w=o.modifiers.new('s','SUBSURF'); w.levels=w.render_levels=1
setup(); c=(0,-.03,1.1); h=.5
for i,(az,el) in enumerate(((0,0),(35,0),(90,0),(180,0),(0,25),(35,-10))): cam(az,el,c,h,620,620,out=R+f'tmp/v_{n}_{i}.png')
