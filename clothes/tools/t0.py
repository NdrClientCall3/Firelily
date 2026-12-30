import sys; sys.path.insert(0,'G:/Firelily_game/model3d/clothes/tools'); from lib import *
clear(); body(()); ctx(); setup()
for i,a in enumerate((0,31,90,180)): cam(a,out=R+f'tmp/t0_{i}.png')
cam(0,0,(0,0,1.12),.45,900,700,out=R+'tmp/t0_4.png'); cam(20,-25,(.12,0,1.1),.3,900,700,out=R+'tmp/t0_5.png')
