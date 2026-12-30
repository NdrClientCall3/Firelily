import bpy,numpy as np,json
bpy.ops.wm.open_mainfile(filepath='G:/Firelily_game/model3d/body3/火莉莉_身体_已绑定.blend'); m=bpy.data.objects['身体_正式'].data; V=np.array([v.co[:] for v in m.vertices]); O=np.load('G:/Firelily_game/model3d/clothes/b5/body.npz')['v']; rj=json.load(open('G:/Firelily_game/model3d/body3/bind/rig.json',encoding='utf8')); h=lambda b,e='head':np.array((rj[b][e][0],-rj[b][e][2],rj[b][e][1])); a,b=h('uarmL'),h('uarmL','tail'); d=(b-a)/np.linalg.norm(b-a); print('肩',a,'肘',b,len(V))
for t in(.05,.08,.10,.12,.14,.16,.18,.2):
    r=[]
    for X in(O,V): q=X[(X[:,0]>.09)]-a; l=q@d; p=q-l[:,None]*d; rr=np.linalg.norm(p,axis=1); k=(np.abs(l-t)<.006)&(rr<.07); c=p[k].mean(0); w=np.linalg.norm(p[k]-c,axis=1); r.append((round(w.mean()*1e3,1),round(w.max()*1e3,1),(c*1e3).round(1).tolist()))
    print(t,'旧',r[0],'新',r[1])
