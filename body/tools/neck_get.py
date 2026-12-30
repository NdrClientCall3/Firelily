import bpy,numpy as np
bpy.ops.wm.open_mainfile(filepath='G:/Firelily_game/model3d/head/火莉莉_头.blend')
o=bpy.data.objects['头']; P=np.array([v.co[:] for v in o.data.vertices])
r=[i for i in range(len(P)) if P[i,2]<1.2668]
nb={i:[] for i in r}
for e in o.data.edges:
    a,b=e.vertices
    if a in nb and b not in nb: nb[a].append(b)
    if b in nb and a not in nb: nb[b].append(a)
r=sorted(r,key=lambda i:np.arctan2(P[i,0],-(P[i,1]+.01)))
R=P[r]; U=np.array([P[nb[i][0]] for i in r]); print(len(r),[len(nb[i]) for i in r]); print(np.c_[R,U].round(4))
np.savez('G:/Firelily_game/model3d/body/tmp/neck.npz',R=R,U=U)
