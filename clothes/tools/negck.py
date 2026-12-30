import bpy,numpy as np
exec(open('G:/Firelily_game/model3d/clothes/tools/gapck.py',encoding='utf8').read().split("for f,t in")[0])
bf=b[2]
for n in('白短袖_正式','上衣_正式'):
    P,F,M=get(R+'clothes/火莉莉_衣服_已绑定.blend',[n])[n]; k=sorted({i for p,m in zip(F,M) if m!='mline' for i in p}); o=[]
    for i in k:
        c,nn,f,r=T.find_nearest(Vector(P[i])); s=r if (Vector(P[i])-c).dot(nn)>0 else -r
        if s<.004: o.append((round(s*1e3,1),(P[i]*1e3).round().tolist(),bf[f]))
    print('负',n,len(o),sorted(o)[:8],{m:sum(x[2]==m for x in o) for m in set(bf)})
