import sys; sys.path.insert(0,'G:/Firelily_game/model3d/body2/steps'); from lib import *
b=Body('10'); c=(0,0,.80); f=(0,0,.80)
V={'正':(0,0,c,1.24,1.66,520),'侧':(90,0,c,.50,1.66,520),'背':(180,0,c,1.24,1.66,520),'半侧':(-35,8,c,1.10,1.66,520),'底':(0,-90,(0,0,.8),1.24,.40,520)}
shots(b,'A低',V); shots(b,'A细',V,wire=False,sub=2); shots(b,'A细线',V,wire=True,sub=2)
shots(b,'A03',{'低':(192,3,c,1.24,1.66,700)}); shots(b,'A03',{'细':(192,3,c,1.24,1.66,700)},wire=False,sub=2)
