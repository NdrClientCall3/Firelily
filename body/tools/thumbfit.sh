cd "$(dirname "$0")/.."; export PYTHONUTF8=1; P=D:/apps/freecad/bin/python.exe
for n in 握拳 比食指 捏合 半握; do $P tools/thumbfit.py $n & done; wait
$P -c "
import json;o={}
for n in('握拳','比食指','捏合','半握'): o.update(json.load(open('tmp/thumb_%s.json'%n,encoding='utf8')))
json.dump(o,open('tmp/thumb.json','w',encoding='utf8'),ensure_ascii=False)"
