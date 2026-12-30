# 第 13 步（插入 YT手_2 734–785 秒）：甲。甲区加一圈；圈出甲面；甲面沉进肉里、横向微弧；前缘裂开，下面补面，甲尖略伸出指肉
import sys; sys.path.insert(0,'G:/Firelily_game/model3d/body2/steps'); from hand import *
b=Body('12'); h=Hand('+','手'); f=Hand('+','指'); Y=-.0067; V={'甲顶':(0,90,(.690,Y,1.18),.045,.027,18000),'甲侧':(0,0,(.690,0,1.180),.045,.027,18000),'甲斜':(62,28,(.692,Y,1.180),.045,.027,18000)}
f.cut([('mN%d'%i,'mT%d'%i) for i in range(1,9)],A8('mL'),.52); f.ring(A8('mL'),(.6958,Y,1.1804),.0079,.0075,20)          # 734 秒：甲区加一圈
for r,k in(('N',.0001),('L',.0007),('T',.0007)):                            # 甲区两侧的点往外往下拉，甲面占指宽七成多
    for c,s in((8,1),(2,-1)): v=f.v('m%s%d'%(r,c)); v.co.y+=s*k; v.co.z-=k*.45
shotsH('13',[b,h,f],{'圈 '+k:v for k,v in V.items()},arm=False)
def nail(f,p,groove=.00042,rim=.00034,lift=.00030,front=.0016):
    """p 是手指前缀。甲区 3 行 3 列；沿边先往下沉一圈成甲沟，再抬起成甲边；前缘往前伸，下面补面"""
    rc=[(r,c) for r in 'NLT' for c in(8,1,2)]; S={k:vv(f.v(p+k[0]+str(k[1])).co) for k in rc}
    ax=S['T',1]-S['N',1]; ax/=np.linalg.norm(ax); sd=S['L',8]-S['L',2]; sd-=ax*(sd@ax); sd/=np.linalg.norm(sd); up=np.cross(ax,sd)
    for r0,r1 in('NL','LT'):
        for c0,c1 in((8,1),(1,2)): f.bm.faces.remove(f.fc([p+r0+str(c0),p+r0+str(c1),p+r1+str(c1),p+r1+str(c0)]))
    per=[('N',8),('N',1),('N',2),('L',2),('T',2),('T',1),('T',8),('L',8)]; inn={8:-1,1:0,2:1}
    for r,c in per:
        q=S[r,c]; o=sd*inn[c]+ax*{'N':1,'L':0,'T':-.0}[r]; 
        if r=='T': g=q+ax*front*.35+sd*inn[c]*groove-up*.0002; e=q+ax*(front+(.0009 if c==1 else -.0004))+sd*inn[c]*(groove+rim)+up*(lift+(.0003 if c!=1 else 0))
        else: g=q+o*groove-up*.00055; e=q+o*(groove+rim)+up*(-lift*.35 if r=='N' else lift)
        f.add(g,p+'g'+r+str(c)); f.add(e,p+'e'+r+str(c))
    cen=S['L',1]+up*(lift+.00005); 
    f.bm.verts.remove(f.v(p+'L1')); f.add(cen,p+'L1')
    for i in range(8):
        (r0,c0),(r1,c1)=per[i],per[(i+1)%8]; a,b=r0+str(c0),r1+str(c1)
        f.face([p+a,p+b,p+'g'+b,p+'g'+a]); q=f.face([p+'g'+a,p+'g'+b,p+'e'+b,p+'e'+a]); q.material_index=2
    for r0,r1 in('NL','LT'):
        for c0,c1 in((8,1),(1,2)): m=lambda r,c:p+'L1' if (r,c)==('L',1) else p+'e'+r+str(c); q=f.face([m(r0,c0),m(r0,c1),m(r1,c1),m(r1,c0)]); q.material_index=2
if __name__=='__main__':
    nail(f,'m')
    for i in(4,5,6): f.v('mT%d'%i).co.x-=.0006; f.v('mL%d'%i).co.z-=.0004                                   # 785 秒：指肚饱满，从甲下圆着收回
    saveall('13',[b,h,f]); shotsH('13',[b,h,f],V,arm=False); shotsH('13',[b,h,f],{'细 '+k:v for k,v in V.items()},sub=2,wire=False,arm=False); shotsH('13',[b,h,f],{'细线 '+k:v for k,v in V.items()},sub=2,arm=False,lw=.7)
    shotsH('13',[b,h,f],{'顶全':(0,90,(.67,Y,1.18),.09,.054,9000),'侧全':(0,0,(.67,0,1.183),.09,.054,9000)},sub=2,arm=False,lw=.7)
