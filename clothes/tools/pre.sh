# 快速预览裁片（不进 Blender 布料）：SM GR IT 环境变量，bash pre.sh 键=值
cd "$(dirname "$0")"; export PYTHONUTF8=1; /d/apps/blender/blender.exe -b --factory-startup --python pen.py -- "$@" 2>&1 | grep -E "min|摆位|Error|line [0-9]"
cd ../tmp; /d/apps/freecad/bin/python.exe ../tools/sheet.py pre.png 480 正面=v_w0_0.png 半侧=v_w0_1.png 正侧=v_w0_2.png 背面=v_w0_3.png NL 俯=v_w0_4.png 仰=v_w0_5.png
