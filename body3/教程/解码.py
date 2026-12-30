# 用法：解码.py 文件短名 输出.jpg（短名=工具结果文件末尾那串字母）
import sys,re,base64
D="D:/文件/Claude/projects/G--Firelily-game/85215e7b-820c-479e-ac53-895e1d8adbd3/tool-results"
for a in sys.argv[1:]:
    n,o=a.split('='); t=open(f'{D}/mcp-Claude_Browser-javascript_tool-{n}.txt',encoding='utf-8').read()
    open(o,'wb').write(base64.b64decode(re.search(r'base64,([A-Za-z0-9+/=]+)',t).group(1)))
