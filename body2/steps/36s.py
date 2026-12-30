import sys; sys.path.insert(0,'G:/Firelily_game/model3d/body2/steps'); from withhead import *
b=Whole('36'); L=load(False)
for m in bpy.data.materials:
    if not m.name.startswith('tmp'): m.diffuse_color={'lash':(.2,.2,.2,1),'iris':(.35,.35,.35,1),'mline':(.3,.3,.3,1),'crease':(.3,.3,.3,1),'brow':(.4,.4,.4,1)}.get(m.name.split('.')[0],(.62,.63,.64,1))
V={'正颈':(0,0,(0,0,1.25),.30,.18,3600),'侧颈':(90,0,(0,0,1.25),.30,.18,3600),'背颈':(180,0,(0,0,1.25),.30,.18,3600),'半颈':(-28,6,(0,0,1.24),.34,.204,3300)}
shotsH('36',[b],V); shotsH('36',[b],{'细 '+k:v for k,v in V.items()},sub=1,wire=False)
