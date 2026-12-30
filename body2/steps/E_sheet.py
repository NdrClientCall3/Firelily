import sys; sys.path.insert(0,'steps'); from compose import *
W=3300; ref=Image.open('tmp_a/ref_ke.png').convert('RGB'); im=lambda tag,k,n:Image.open(T+'E_%s_%s_%s.png'%(tag,k,n)).convert('RGB'); R=[]
def row(L,h):
    k=[i.width/i.height for i,_ in L]; w=W/sum(k); hh=min(h,round(w)); o=Image.new('RGB',(W,hh),(30,30,30)); x=0
    for (i,t),a in zip(L,k): q=i.resize((round(hh*a),hh),1); o.paste(lab(q,t),(x,0)); x+=q.width
    return o
K=['膝正','膝侧','膝背','膝半']; E=['肘后','肘前','肘侧']; N=['脖正','脖侧','脖背']
for tg,nm in(('前','改前'),('后','改后')):
    for kd,kn in(('灰','灰模'),('色','上色')): R.append(row([(im(tg,kd,n),'%s %s %s'%(nm,kn,n)) for n in K+E],560))
R.append(row([(ref.crop((0,0,1050,1480)),'原图 03 腿后'),(im('后','色','膝背斜'),'改后 同角度'),(ref.crop((1065,0,2075,1480)),'原图 03 手臂'),(ref.crop((2090,0,3340,1250)),'原图 02 右臂'),(ref.crop((3355,0,4480,1250)),'原图 02 左臂')],900))
for tg,nm in(('前','改前'),('后','改后')): R.append(row([(im(tg,kd,n),'%s %s %s'%(nm,kn,n)) for kd,kn in(('灰','灰模'),('色','上色')) for n in N],560))
o=Image.new('RGB',(W,sum(r.height for r in R)+8*len(R)),(20,20,20)); y=0
for r in R: o.paste(r,(0,y)); y+=r.height+8
o.save('out/E_膝肘.png'); print(o.size)
