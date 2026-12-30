import bpy,numpy as np,json
bpy.ops.wm.open_mainfile(filepath='G:/Firelily_game/model3d/body3/形体3/火莉莉_身体_未绑定.blend'); o=bpy.data.objects['头身']; P=np.array([o.matrix_world@v.co for v in o.data.vertices])
for z in np.arange(.095,.135,.0005):
    k=np.where((np.abs(P[:,2]-z)<.00026)&(P[:,0]>0))[0]
    if len(k): print(round(z,4),len(k))
import collections
E={tuple(e.vertices) for e in o.data.edges}; adj=collections.defaultdict(list)
for a,b in E: adj[a].append(b); adj[b].append(a)
k=[i for i in range(len(P)) if abs(P[i,2]-.1035)<.0016 and P[i,0]>0]; print(len(k)); s=set(k); L=[k[0]]
while True:
    n=[v for v in adj[L[-1]] if v in s and v not in L]
    if not n: break
    L.append(n[0])
Q=P[L]; print(len(L),Q.round(4).tolist()); json.dump(Q.tolist(),open('G:/Firelily_game/model3d/body3/脚2/steps/踝口.json','w')); print(Q.min(0),Q.max(0),(Q.min(0)+Q.max(0))/2)
up=[max((v for v in adj[i] if v not in s),key=lambda v:P[v,2]) for i in L]; print('上一圈',P[up].round(4).tolist())
