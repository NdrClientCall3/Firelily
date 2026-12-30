# cmp.py 输出 模式:视角,.. 高：上排参考 下排模型
import sys; sys.path.insert(0,'tools'); from sheet import *
out,rows,H=sys.argv[1],sys.argv[2],int(sys.argv[3]); R=[];M=[]
for r in rows.split('/'):
    m,vs=r.split(':')
    for v in vs.split(','):
        i=Image.open('tmp/%s_%s.png'%(m,v)).convert('RGB'); i=i.resize((int(i.width*H/i.height),H),Image.LANCZOS); M.append(i)
        if v in hv.CAM: R.append(ref(v,4).resize(i.size,Image.LANCZOS))
col([row(R),row(M)] if R else [row(M)]).save(out)
