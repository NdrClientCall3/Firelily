import bpy,sys,numpy as np
R='G:/Firelily_game/model3d/body3/'; Q={}
for tag,f in (('前',R+'steps/07_调直前.blend'),('后',R+'火莉莉_身体_未绑定.blend')):
    bpy.ops.wm.open_mainfile(filepath=f); o=bpy.data.objects['头身']; Q[tag]=np.array([v.co[:] for v in o.data.vertices]); mt=np.zeros(len(Q[tag]),int)
    F=[tuple(p.vertices) for p in o.data.polygons]; face={i for p in o.data.polygons if o.data.materials[p.material_index].name in('face','ear','mouthin','lash') for i in p.vertices}; Q[tag+'F']=F
    dg=bpy.context.evaluated_depsgraph_get(); P=np.array([v.co[:] for v in o.evaluated_get(dg).data.vertices])*1000
    r=[]
    for n,z in (('踝',110),('小腿',330),('膝',465),('大腿',600),('胯',800),('腰',970),('胸',1100),('脖根',1255),('脖',1275)):
        s=P[(abs(P[:,2]-z)<9)&(abs(P[:,0])<(108 if z>900 else 150))]; 
        if z in(600,800): s=s[abs(s[:,0])<125]
        r.append(f'{n}{(s[:,1].min()+s[:,1].max())/2:+.0f}')
    print(tag,*r); print('  肩线 x:z',*[f'{x}:{P[(abs(P[:,0]-x)<4)&(P[:,2]>1100)&(P[:,2]<1262)][:,2].max():.0f}' for x in range(44,145,8)])
print('点序一致',Q['前F']==Q['后F'],len(Q['前'])); d=np.abs(Q['后']-Q['前']).max(1)*1000; f=np.array(sorted(face)); A=Q['前']
g=f[(d[f]>.05)]; print('头的点里动了',len(g),'最高z',A[g,2].max().round(4),'其中 x>45mm 的',[(A[i]*1000).round(0).tolist()+[round(d[i],2)] for i in g if A[i,0]>.045][:12]); j=[i for i in f if A[i,1]<-.066]; print('下颌、脸前部最大位移毫米',d[j].max())
e=[i for i in range(len(A)) if A[i,2]<.1]; print('脚变形毫米',np.ptp((Q['后']-Q['前'])[e],0)*1000)
