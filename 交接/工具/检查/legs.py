import bpy,numpy as np
o=bpy.data.objects.get('素体_正式') or bpy.data.objects['素体']; dg=bpy.context.evaluated_depsgraph_get(); print([x.name for x in bpy.data.objects if x.type=='MESH'][:12])
e=o.evaluated_get(dg); me=e.to_mesh(); V=np.array([o.matrix_world@v.co for v in me.vertices]); mats=[m.name for m in o.data.materials]; E=np.array([x.vertices[:] for x in me.edges]); mi=np.zeros(len(V),int)
for p in me.polygons:
    for v in p.vertices: mi[v]=p.material_index
print(mats)
def sec(z,sel):
    a,b=V[E[:,0]],V[E[:,1]]; k=((a[:,2]-z)*(b[:,2]-z)<0)&sel(E); t=(z-a[k,2])/(b[k,2]-a[k,2]); P=a[k]+(b[k]-a[k])*t[:,None]; return P
S=mats.index('skin')
for z in (.61,.58,.55,.5,.46,.43,.4,.36,.33,.3,.25,.2,.15,.1,.08):
    P=sec(z,lambda E:(mi[E[:,0]]==S)&(mi[E[:,1]]==S)); L=P[(P[:,0]>0.0)&(P[:,0]<.2)]; print('LEG z%.2f'%z,'x %.0f..%.0f w %.1f d %.1f'%(L[:,0].min()*1e3,L[:,0].max()*1e3,np.ptp(L[:,0])*1e3,np.ptp(L[:,1])*1e3))
for z in (1.22,1.18,1.14,1.1,1.05,1.0,.95,.92,.9,.88,.85,.8,.75,.7,.65,.63):
    P=sec(z,lambda E:(mi[E[:,0]]!=S)&(mi[E[:,1]]!=S)); L=P[np.abs(P[:,0])<.3]; print('CLO z%.2f'%z,'w %.0f d %.0f'%(np.ptp(L[:,0])*1e3,np.ptp(L[:,1])*1e3))
