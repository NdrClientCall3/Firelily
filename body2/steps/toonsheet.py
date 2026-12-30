import sys; sys.path.insert(0,'steps'); from compose import *
st=sys.argv[1]; J=Image.open(MD+'refs/身体/手.jpg').convert('RGB'); B=[(60,15,325,430),(480,15,745,430),(870,15,1135,430),(1280,15,1545,430),(60,470,325,885),(460,470,725,885),(870,470,1135,885),(1270,470,1535,885)]; w,h=420,456; N='手背 掌心 拇指侧 小指侧 指尖朝前 手背半侧 掌心半侧 手背+线'.split(); o=Image.new('RGB',(8*w,2*h+420),(60,60,60))
for i in range(8): o.paste(lab(fit(J.crop(B[i]),w,h),'手.jpg'),(i*w,0)); o.paste(lab(fit(Image.open(T+'toon_%s_%d.png'%(st,i)).convert('RGB'),w,h),'我 '+N[i]),(i*w,h))
R=Image.open(T+'refhands.png'); k=min(8*w/R.width,420/R.height); o.paste(lab(R.resize((int(R.width*k),int(R.height*k)),1),'原图 03 举手、02 捏信封、02 扒箱沿、03 拿钥匙（刻度 10 毫米）'),(0,2*h)); o.save('tmp_a/toonsheet_%s.png'%st); print(o.size)
