import json,sys,base64
d=json.load(open(sys.argv[1],encoding='utf-8')); t=d[0]['text'] if isinstance(d,list) else d
i=t.index('base64,')+7; j=i
while j<len(t) and (t[j].isalnum() or t[j] in '+/='): j+=1
open(sys.argv[2],'wb').write(base64.b64decode(t[i:j])); print(t[:20])
