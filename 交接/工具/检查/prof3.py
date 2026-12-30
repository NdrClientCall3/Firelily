import bpy,numpy as np
bpy.ops.wm.open_mainfile(filepath='G:/Firelily_game/model3d/body3/形体3/火莉莉_身体_未绑定.blend')
o=bpy.data.objects.get('头身') or max([o for o in bpy.data.objects if o.type=='MESH'],key=lambda o:len(o.data.vertices)); print('OBJ',o.name)
e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); P=np.array([v.co[:] for v in e.vertices]); E=np.array([k.vertices[:] for k in e.edges]); r=[]
for z in np.arange(.55,1.28,.01):
    a,b=P[E[:,0]],P[E[:,1]]; k=(a[:,2]-z)*(b[:,2]-z)<0; a,b=a[k],b[k]; t=((z-a[:,2])/(b[:,2]-a[:,2]))[:,None]; q=(a+(b-a)*t)[:,:2]; lim=.10 if z>.98 else .135; w=q[np.abs(q[:,0])<lim]; c=w[np.abs(w[:,0])<.012]
    r.append((z,w[:,1].min()*1e3,w[:,1].max()*1e3,(c[:,1].min()*1e3 if len(c) else np.nan),(c[:,1].max()*1e3 if len(c) else np.nan),np.abs(w[:,0]).max()*2e3))
np.save('D:/文件/claude_temp/claude/s/993702849128/scratchpad/prof/body.npy',np.array(r))
