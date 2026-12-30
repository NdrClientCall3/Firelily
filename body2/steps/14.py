# 第 14 步（440–492 秒）：复制成四根加拇指，长短、粗细、朝向各不同，微微张开；指根顶面排成弧；相邻指根的点两两并到一起成指缝
import sys; sys.path.insert(0,'G:/Firelily_game/model3d/body2/steps'); from hand import *
b=Body('13'); h=Hand('+','手'); f=Hand('+','指'); Y=-.0067; O=np.array([.638,Y,1.1885]); SRC=[(v[f.L].decode()[1:],vv(v.co)) for v in f.bm.verts]; FC=[([v[f.L].decode()[1:] for v in q.verts],q.material_index) for q in f.bm.faces]
NM=np.array([0,15,27.5,31.9,38,47.2,53,66])                                    # 中指各圈到指根的距离（毫米）
# 前缀: 指根, 各圈新距离, 宽比, 厚比, yaw, 往下, roll（甲面朝向）
FG={'i':((.6345,-.0228,1.1878),[0,13.6,24.8,28.9,34.6,43.2,48.0,59.8],.97,.97,-5,1,9),
    'm':((.6380,-.0067,1.1890),list(NM),1.,1.,0,0,1),
    'r':((.6362,.0088,1.1876),[0,13.0,24.0,28.0,33.2,41.2,46.2,57.8],.94,.94,5.5,1.5,-7),
    'p':((.6305,.0222,1.1846),[0,9.4,17.0,20.2,24.2,30.6,34.4,43.4],.81,.82,9,2,-9),
    't':((.6005,-.0360,1.1710),[0,10.5,18.0,21.2,25.4,29.4,32.6,46.0],1.10,1.02,-34,6,44)}
f.bm.clear(); f.L=f.bm.verts.layers.string.new('n')
if True:                                                                       # 444 秒：先原样复制四份排开
    for k,(o,*_ ) in FG.items():
        for n,p in SRC: f.add(p+[0,o[1]-Y,0],k+n)
        for ns,m in FC: q=f.face([k+n for n in ns]); q.material_index=m
    shotsH('14',[b,h,f],{'复制':top(.62,-.004,.24,3500)})
for k,(o,S,kw,kh,yaw,dn,roll) in FG.items():                                   # 448–472 秒：逐根缩放、转、摆
    R=Matrix.Rotation(math.radians(yaw),3,'Z')@Matrix.Rotation(math.radians(dn),3,'Y')@Matrix.Rotation(math.radians(roll),3,'X')
    for n,p in SRC: d=p-O; f.v(k+n).co=Vector(o)+R@Vector((np.interp(d[0]*1e3,NM,S)/1e3 if d[0]*1e3<=66 else (S[-1]+(d[0]*1e3-66))/1e3,d[1]*kw,d[2]*kh))
shotsH('14',[b,h,f],{'摆':top(.62,-.004,.24,3500)}); shotsH('14',[b,f],{'指根1':(-90,-42,(.645,-.007,1.184),.075,.045,10000)},arm=False)
for a,c,n in(('i','m','A'),('m','r','Bw'),('r','p','Cw')):                      # 476–488 秒：指缝并点，中间那点往指尖方向送，成弧
    for x,y,z,d in((8,2,'1',(-.0004,0,-.0010)),(7,3,'2',(.0042,0,-.0010)),(6,4,'3',(.0030,0,.0012))): q='w'+n[0]+z; f.merge(a+'B%d'%x,c+'B%d'%y,q); f.v(q).co+=Vector(d)
if __name__=='__main__':
    saveall('14',[b,h,f]); shotsH('14',[b,f],{'指根2':(-90,-42,(.645,-.007,1.184),.075,.045,10000)},arm=False); shotsH('14',[b,h,f],{'正对':(90,0,(.7,-.008,1.180),.14,.084,6000),'顶全':top(.62,-.004,.24,3500),'侧全':front(.62,1.18,.24,3500)})
