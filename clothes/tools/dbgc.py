import sys; sys.path.insert(0,'G:/Firelily_game/model3d/clothes/tools'); from lib import *; import pattern as pt, collar as co, fit
clear(); M=np.load(R+'tmp/P_shirt_m.npz'); T=tree(mesh('a',M['P'],M['F'])); print('YS',fit.YS)
for x in np.arange(.06,.15,.01): h=T.ray_cast(Vector((x,fit.YS-.008,1.45)),Vector((0,0,-1))); print('x%.3f 衣面 z %.4f 身体 %.4f'%(x,h[0].z,fit.top(x)))
c=np.load(R+'tmp/P_collar.npz'); print(c['P'][c['I'][:39+10,-1]][::2].round(4))
