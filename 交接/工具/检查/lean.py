import bpy,numpy as np
bpy.ops.wm.open_mainfile(filepath='G:/Firelily_game/model3d/body3/火莉莉_身体_未绑定.blend')
o=bpy.data.objects['头身']; e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); P=np.array([v.co[:] for v in e.vertices])*1000
E=np.array([k.vertices[:] for k in e.edges])
def sec(z,x0,x1):
    a,b=P[E[:,0]],P[E[:,1]]; k=(a[:,2]-z)*(b[:,2]-z)<0; a,b=a[k],b[k]; t=((z-a[:,2])/(b[:,2]-a[:,2]))[:,None]; q=a+(b-a)*t; q=q[(q[:,0]>x0)&(q[:,0]<x1)]; return q[:,1].min(),q[:,1].max()
for n,z,x0,x1 in [('头 眉高',1420,-60,60),('头 耳高',1390,-60,60),('下巴颈',1290,-45,45),('脖根',1250,-45,45),('胸上',1180,-60,60),('胸',1100,-80,80),('腰',950,-90,90),('胯',780,-120,120),('大腿',620,5,130),('膝上',500,5,130),('膝',460,5,130),('小腿',340,5,130),('小腿下',200,5,130),('踝',100,5,130)]:
    f,b=sec(z,x0,x1); print('L %-6s z%4d 前%6.0f 后%6.0f 中%6.0f'%(n,z,f,b,(f+b)/2))
k=P[:,2]<8; print('L 脚底接地 前%.0f 后%.0f'%(P[k][:,1].min(),P[k][:,1].max()))
w=[];F=[p.vertices[:] for p in e.polygons]
c=np.array([P[list(f)].mean(0) for f in F]); 
v=0;m=np.zeros(3)
for f in F:
    q=P[list(f)]
    for i in range(1,len(q)-1):
        d=np.dot(q[0],np.cross(q[i],q[i+1]))/6; v+=d; m+=d*(q[0]+q[i]+q[i+1])/4
print('L 重心 y %.0f z %.0f 体积%.1f升'%(m[1]/v,m[2]/v,v/1e6))
