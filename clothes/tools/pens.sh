for s in .15 .4; do SM=$s /d/apps/blender/blender.exe -b --factory-startup --python pen.py 2>&1 | grep -E "比|Error|line"; for i in 0 1 3; do cp ../tmp/v_w0_$i.png ../tmp/v_sm${s}_$i.png; done; done
