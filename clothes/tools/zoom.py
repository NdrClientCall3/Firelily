import sys; sys.path.insert(0,'G:/Firelily_game/model3d/clothes/tools'); from lib import *
a=args(); n=a[0]; clear(); body((1,)); d=np.load(R+f'tmp/{n}_m.npz'); o=mesh('上衣',d['P'],d['F']); w=o.modifiers.new('s','SUBSURF'); w.levels=w.render_levels=1
if 'wire' in a: wireobj(o,.0003)
setup()
for i,(az,el,c,h) in enumerate([(0,0,(.15,0,1.1),.2),(40,-20,(.15,0,1.08),.2),(150,-10,(.15,0,1.08),.2),(95,5,(.15,0,1.1),.25)]): cam(az,el,c,h,520,520,out=R+f'tmp/z{i}.png')
