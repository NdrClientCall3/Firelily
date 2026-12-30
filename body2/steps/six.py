import sys; sys.path.insert(0,'steps'); from compose import *
st=sys.argv[1]; N=[a.split(':') for a in sys.argv[2:]]; o=Image.new('RGB',(1700,520*((len(N)+1)//2)))
for i,q in enumerate(N): o.paste(lab(fit(own(st,q[0],q[1] if len(q)>1 else None),850,520),q[0]),(i%2*850,i//2*520))
o.save('tmp_a/six.png')
