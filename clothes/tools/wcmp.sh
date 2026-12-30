# 跑一版并同时看起始摆位 W 和布料结果：bash wcmp.sh 名字 键=值...
cd "$(dirname "$0")"; n=$1; shift; timeout 118 /d/apps/blender/blender.exe -b --factory-startup --python sim_shirt.py -- $n "$@" 2>&1 | grep -E "帧 (20|24)|Error|line"
/d/apps/freecad/bin/python.exe -c "
import numpy as np; d=dict(np.load('../tmp/$n.npz')); d['P']=d['W']; np.savez('../tmp/${n}W.npz',**d)"
bash look.sh $n; bash look.sh ${n}W; cd ../tmp; /d/apps/freecad/bin/python.exe ../tools/sheet.py cmp.png 480 $n=v_${n}_0.png a=v_${n}_1.png b=v_${n}_2.png c=v_${n}_3.png NL W=v_${n}W_0.png a=v_${n}W_1.png b=v_${n}W_2.png c=v_${n}W_3.png
