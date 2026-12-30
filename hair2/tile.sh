cd /g/Firelily_game/model3d/hair2; /d/apps/freecad/bin/python.exe -c "
from PIL import Image
L=[Image.open('$1/头部_%s.png'%n).convert('RGB').resize((1250,1250),Image.LANCZOS) for n in('正','半侧','侧','后半侧')]
o=Image.new('RGB',(2500,2500))
for k,i in enumerate(L):o.paste(i,((k%2)*1250,k//2*1250))
o.save('tmp/t.png')"
