# 第 24 步（插入 脚_2 700–860 秒）：趾甲。同手指甲：圈出甲床，沉下，横向微弧，前缘分开；短圆
import sys; sys.path.insert(0,'G:/Firelily_game/model3d/body2/steps'); from foot import *
b=Body('23'); h=Hand('+','手'); o=Foot('+','脚'); t=Foot('+','趾'); W=TOE[1][4]*1.04; L=tl(1); V={'甲顶':(0,90,tuple(pw(-20,184,20)),.050,.030,16000),'甲斜':(-20,42,tuple(pw(-20,184,13)),.050,.030,16000),'甲侧':(-90,0,tuple(pw(-20,180,13)),.050,.030,16000)}
t.cut([('12'+c,'13'+c) for c in 'abcdeg'],' '.join('1L'+c for c in 'abcdeg'),.45); t.move('1La 1Lb',(0,0,.0010)); shotsH('24',[b,o,t],{'圈 甲斜':V['甲斜']},arm=False)                          # 甲区加一圈
def nail(p,ax,groove=.0008,rim=.0007,lift=.0006,front=.0011):
    """甲区 2 个面：甲沟一圈（沉）、甲边一圈（抬）、甲面一圈（再抬，成横向弧）"""
    ax=np.array(ax); per=['La','Lb','3b','4b','4a','3a']; S={k:vv(t.v(p+k).co) for k in per}; sd=S['3b']-S['3a']; sd/=np.linalg.norm(sd); ax=ax-sd*(ax@sd); ax/=np.linalg.norm(ax); up=np.cross(sd,ax); up=up if up[2]>0 else -up
    t.bm.faces.remove(t.fc([p+q for q in('La','Lb','3b','3a')])); t.bm.faces.remove(t.fc([p+q for q in('3a','3b','4b','4a')])); w=np.linalg.norm(S['3b']-S['3a'])
    for k in per:
        q=S[k]; i=sd*(1 if k[1]=='a' else -1); r=k[0]
        if r=='4': g=q+i*groove*.5+ax*front*.5-up*.0001; e=q+i*(groove+rim)*.6+ax*front+up*lift*1.4; n=q+i*w*.27+ax*(front+.0007)+up*lift*2.2
        elif r=='L': g=q+(i+ax)*groove-up*.0011; e=q+(i+ax)*(groove+rim)-up*lift*.2; n=q+i*w*.30+ax*(groove+rim+.0009)+up*lift*.7
        else: g=q+i*groove-up*.0011; e=q+i*(groove+rim)+up*lift*.6; n=q+i*w*.30+up*lift*1.9
        for a,z in(('g',g),('e',e),('n',n)): t.add(z,p+a+k)
    for j in range(6):
        a,c=per[j],per[(j+1)%6]; t.face([p+a,p+c,p+'g'+c,p+'g'+a])
        for x,y in(('g','e'),('e','n')): t.face([p+x+a,p+x+c,p+y+c,p+y+a]).material_index=2
    t.face([p+'n'+q for q in('La','Lb','3b','3a')]).material_index=2; t.face([p+'n'+q for q in('3a','3b','4b','4a')]).material_index=2
if __name__=='__main__':
    nail('1',tp(1,L*.95,0,14.5)-tp(1,L*.68,0,21)); saveall('24',[b,h,o,t]); shotsH('24',[b,o,t],V,arm=False); shotsH('24',[b,o,t],{'细 '+k:v for k,v in V.items()},sub=2,wire=False,arm=False); shotsH('24',[b,o,t],{'侧全':FV()['侧全'],'顶全':FV()['顶全']},sub=2)
