import bpy,numpy as np
bpy.ops.wm.open_mainfile(filepath='G:/Firelily_game/model3d/body2/火莉莉_身体_未绑定.blend')
print('OBJ',[(o.name,o.type,len(o.data.vertices) if o.type=='MESH' else 0,[m.type for m in o.modifiers]) for o in bpy.data.objects])
o=max([o for o in bpy.data.objects if o.type=='MESH' and '头' not in o.name],key=lambda o:len(o.data.vertices))
dg=bpy.context.evaluated_depsgraph_get(); e=o.evaluated_get(dg).to_mesh(); P=np.array([o.matrix_world@v.co for v in e.vertices]); E=np.array([ed.vertices[:] for ed in e.edges]); print('USE',o.name,len(P))
out={}
for z in np.arange(.60,1.26,.01):
    a,b=P[E[:,0]],P[E[:,1]]; k=(a[:,2]-z)*(b[:,2]-z)<0; a,b=a[k],b[k]; t=((z-a[:,2])/(b[:,2]-a[:,2]))[:,None]; q=(a+(b-a)*t)[:,:2]
    out['%.2f'%z]=q
np.savez('D:/文件/claude_temp/claude/s/993702849128/scratchpad/torso/sec.npz',**out)
