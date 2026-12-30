# 第 15 步（496–548 秒）：掌前宽后窄，切圈；侧面删面切出拇指口；拇指斜着放；手指并进手；补面接上
import sys; sys.path.insert(0,'G:/Firelily_game/model3d/body2/steps'); from hand import *
b=Body('14'); h=Hand('+','手'); f=Hand('+','指')
shotsH('15',[b,h,f],{'放':top(.62,-.004,.24,3500)})
h.cut([('W%d'%i,'E%d'%i) for i in range(1,9)],A8('H'),.17); h.cut([('H%d'%i,'E%d'%i) for i in range(1,9)],A8('U'),.56); shotsH('15',[b,h,f],{'两圈':top(.62,-.004,.24,3500)})        # 500 秒
h.cut([('H%d'%i,'U%d'%i) for i in range(1,9)],A8('G'),.5)                       # 516 秒：中间再一圈
for r,d in(('H',.0006),('G',.0010),('U',.0006)): h.move(' '.join(r+c for c in '812'),(0,0,d))        # 掌背微拱
bmesh.ops.delete(h.bm,geom=list(h.v('G3').link_faces),context='FACES'); shotsH('15',[b,h,f],{'拇指口':(0,0,(.62,0,1.18),.15,.09,5500)})                                     # 524 秒：掌侧 2×2 面删掉，8 点口
h.joinfrom(f); bmesh.ops.delete(f.bm,geom=f.bm.verts[:],context='VERTS'); f.L=f.bm.verts.layers.string.get('n')   # Ctrl+J
hole='H2 H3 H4 G4 U4 U3 U2 G2'.split()
for i in range(8): j=(i+1)%8; h.face([hole[i],hole[j],'tB%d'%(j+1),'tB%d'%(i+1)])                         # 540 秒：F 补 8 个面
if __name__=='__main__':
    bpy.data.objects.remove(f.ob); saveall('15',[b,h]); shotsH('15',[b,h],{'斜':(25,38,(.625,-.02,1.18),.15,.09,5500),'顶':top(.62,-.012,.15,5500),'正':front(.62,1.176,.15,5500),'顶全':top(.62,-.004,.24,3500),'侧全':front(.62,1.18,.24,3500)})
