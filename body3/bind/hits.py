from core import *; from model import Model; from poses import *; import subprocess,sys
M=Model(); L={k:P[k] for k in('站','待机2 重心在左腿','待机3 重心在右腿','迈步','过步','弯腰','坐','蹲','单腿抬','膝90','膝120','肘90','肘130','上举过头','抬臂前90','抬臂侧90')}; L.update({'膝135':both(leg(k=135)),'抬腿110':P['抬腿110'],'握拳':grip('握拳'),'捏合':grip('捏合'),'捏信封':grip('捏信封'),'握钥匙':grip('握钥匙')})
if len(sys.argv)>1: L={k:v for k,v in L.items() if any(q in k for q in sys.argv[1:])}
np.savez(TP+'/hit.npz',F=FQ,rest=HI0,part=M.A['part'],names=np.array(list(L)),**{'X_'+n:M.pose(p)[0] for n,p in L.items()})
r=subprocess.run(['D:/apps/blender/blender.exe','-b','--factory-startup','--python',H+'/hit.py'],capture_output=True).stdout.decode('utf8','ignore'); print('\n'.join(l for l in r.splitlines() if l.startswith('HIT') or 'Error' in l))
