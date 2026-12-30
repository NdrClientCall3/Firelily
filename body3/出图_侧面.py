import sys; sys.path.insert(0,'G:/Firelily_game/model3d/body3/tools')
s=open('G:/Firelily_game/model3d/body3/出图.py',encoding='utf-8').read(); a=sys.argv[sys.argv.index('--')+1:]
s=s.replace("R3+'火莉莉_身体_未绑定.blend'",repr(a[0])).replace("S=np.array([90,8,1194.])",f"S=np.array([90,{a[2]},1194.])")
s=s[:s.index("C=(0,-15,785)")].replace("Ag=comp(armcut())","Ag=(P[:3],[[0,1,2]])")+f"""
C=(0,-15,785)
ln=mk('line',np.array([[.6,-.0128,-.01],[.6,-.0112,-.01],[.6,-.0112,1.6],[.6,-.0128,1.6]]),[[0,1,2,3]],(.9,.15,.1)); allo.append(ln)
cap([body,*cl,ln],[('侧',C)],'tmp/直_{a[1]}侧',760,1320,944,'灰')
cap([body,*cl],[('半侧',C),('背半侧',C),('正',C)],'tmp/直_{a[1]}半',620,1320,770,'灰')
"""
s+="""
cap([body],[('侧',(0,-15,1270)),('半侧',(0,-15,1250)),('正',(0,-15,1250))],'tmp/颈_"""+a[1]+"""',640,520,260,'灰')
"""
exec(compile(s,'出图','exec'))
