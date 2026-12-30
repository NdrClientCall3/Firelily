# 第 16 步（552–592 秒）：抓取和膨胀调虎口、拇指根的肉；顶、侧、掌心都看
import sys; sys.path.insert(0,'G:/Firelily_game/model3d/body2/steps'); from hand import *
b=Body('15'); h=Hand('+','手')
def inflate(c,r,k):
    """膨胀笔刷：半径内的点沿法线往外"""
    h.bm.normal_update(); c=np.array(c)
    for v in h.bm.verts:
        t=np.linalg.norm(vv(v.co)-c)/r
        if t<1: v.co+=v.normal*k*(1-t*t)**2
V={'顶':top(.62,-.012,.15,5500),'侧':front(.62,1.176,.15,5500),'斜侧':(20,14,(.625,-.02,1.178),.15,.09,5500)}
bmesh.ops.recalc_face_normals(h.bm,faces=h.bm.faces)
h.grab((.606,-.026,1.183),(.0035,-.0015,-.0010),.020)                           # 552 秒：虎口往指尖方向带出一片
h.grab((.588,-.030,1.176),(-.0025,-.0050,-.0015),.022)                          # 拇指根桡侧往外，贴底图
h.cut([(a,'tB%d'%i) for i,a in enumerate('H2 H3 H4 G4 U4 U3 U2 G2'.split(),1)],A8('s'),.5)               # 592 秒：掌和拇指之间补一圈
inflate((.594,-.026,1.168),.020,.0040); inflate((.590,-.032,1.175),.016,.0014)                             # 560 秒：拇指根的肉
h.smooth((.600,-.030,1.176),.022,.30,2,'H3 '+A8('tP'))
for i in(5,6,7): v=h.v('s%d'%i); v.co.x+=.0022; v.co.y-=.0008                    # 虎口：一片薄的弧面，不是直角
h.move('G4 H4',(0,0,-.0022)); h.move('H5',(0,0,-.0010)); h.move('G5 U5',(0,.0005,.0016)); h.move('G6 H6 U6 G7',(0,.0008,-.0006))        # 掌心微凹，小指侧留一点肉
saveall('16',[b,h]); shotsH('16',[b,h],V); shotsH('16',[b,h],{'顶全':top(.62,-.004,.24,3500),'侧全':front(.62,1.18,.24,3500),'掌心':(0,-90,(.62,-.004,1.18),.24,.144,3500)}); shotsH('16',[b,h],{'细掌心':(0,-90,(.62,-.004,1.18),.24,.144,3500)},sub=2,wire=False)
