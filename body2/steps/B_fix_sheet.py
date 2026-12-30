import sys; sys.path.insert(0,'steps'); from compose import *
o=Image.new('RGB',(4*700,2*760))
for i,(k,n) in enumerate(((0,'手背'),(1,'掌心'),(4,'指尖朝前'),(5,'手背半侧'))): o.paste(lab(Image.open('tmp_a/toonB0_%d.png'%k).convert('RGB'),'改前 '+n),(i*700,0)); o.paste(lab(Image.open('tmp_a/toon_21_%d.png'%k).convert('RGB'),'改后 '+n),(i*700,760))
o.save('out/B_小修.png')
