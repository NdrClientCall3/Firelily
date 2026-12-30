# 看穿检查：洋红底，每 10 度一张、俯仰 -10/0/25，数被头发围住的背景块。blender -b x.blend --python holes.py ；再用 python holes.py 数
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
V=['y%d_%d'%(y,p) for p in(-10,0,25) for y in range(0,360,10)]
try: import bpy
except ImportError: bpy=None
if bpy:
    import wb,bpy; wb.hide_extra(); wb.setup('split'); sc=bpy.context.scene; sh=sc.display.shading; sh.light='FLAT'; sh.show_cavity=False; sh.show_object_outline=False; sc.display.render_aa='OFF'; sc.world.color=(1,0,1)
    for m in bpy.data.objects:
        if m.type=='MESH' and '发' not in m.name: m.color=(.5,.5,.5,1)
        if m.name.startswith('碎'): m.hide_render=True
    os.makedirs('tmp/hole',exist_ok=True)
    for v in V: wb.render(v,1.5,'tmp/hole/%s.png'%v)
else:
    import numpy as np; from PIL import Image; from scipy import ndimage as nd; tot=0
    for v in V:
        a=np.asarray(Image.open('tmp/hole/%s.png'%v).convert('RGB')).astype(int); m=(a[...,0]>240)&(a[...,1]<15)&(a[...,2]>240); l,n=nd.label(m); b=set(np.unique(np.r_[l[0],l[-1],l[:,0],l[:,-1]])); o=[(int((l==i).sum()),)+tuple(int(c) for c in nd.center_of_mass(l==i)) for i in range(1,n+1) if i not in b and (l==i).sum()>=3]
        if o: print(v,[('面积%d'%x[0],'行%d列%d'%x[1:]) for x in sorted(o,reverse=True)[:4]]); tot+=1
    print('有封闭空隙的角度',tot,'/',len(V))
