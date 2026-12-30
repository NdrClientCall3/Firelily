import sys; sys.path.insert(0,'G:/Firelily_game/model3d/clothes/tools'); from lib import *; import pattern as pt
clear(); body(()); V,F,S,ID=pt.build(); o=mesh('上衣',pt.wrap(pt.PRM,V,ID),F,S); wireobj(o,.0004); setup()
for i,(az,el) in enumerate(((0,0),(35,0),(90,0),(180,0),(0,25),(35,-10))): cam(az,el,(0,-.03,1.1),.5,620,620,out=R+f'tmp/v_w0_{i}.png')
