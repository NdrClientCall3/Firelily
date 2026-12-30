import sys; sys.path.insert(0,'steps'); from compose import *
st=sys.argv[1]; N='正 内侧 外侧 后 顶 底 内侧半 外侧半 内侧半+线 外侧半+线 前上'.split(); o=Image.new('RGB',(6*560,2*608),(60,60,60))
for i,n in enumerate(N): o.paste(lab(fit(Image.open(T+'toonF_%s_%d.png'%(st,i)).convert('RGB'),560,608),n),(i%6*560,i//6*608))
o.save('tmp_a/footsheet.png')
