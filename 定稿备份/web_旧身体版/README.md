# 火莉莉（网页版，全身）

启动：`node G:/Firelily_game/model3d/web/tools/serve.mjs`，然后打开 http://127.0.0.1:8130/ 。手机同一局域网看：命令后面加 `--lan`，用电脑的局域网地址打开。不能直接双击 index.html。

## 重新导出
头、头发、身体或 rig 有改动后，重跑这一条（约 15 秒，后面加 `high` 或 `low` 只出一份）：

`D:/apps/blender/blender.exe -b --factory-startup --python G:/Firelily_game/model3d/web/tools/export.py`

有 `body2/火莉莉_身体.blend` 就用新身体（骨架 `body2/rig.json`、形变 `body2/correctives.json`），没有就用旧的 `body/`。只读源文件，写到 `models/`：`firelily.glb`（头、头发、身体）、`firelily_low.glb`（手机），衣服每件一个 `wear/名字.glb`（低面版加 `_low`），各自带 `.gz`（网页优先取这份），还有 `wear.json`、`rig.json`、`correctives.json`、`bones.json`。身体和衣服必须同一次导出，点的次序才对得上。身体缺 `_PN` 等属性时自动用后备算法，日志里会写。脖子接缝那行的偏差应在 0.5 毫米以内。想用别的副本试导，先设环境变量 `FL_BODY`（blend）和 `FL_RIG`（rig.json）。

## 文件
- `index.html` `viewer.js`：页面。截图参数 `?shot=1&view=full|upper|face|hand&act=idle&at=秒&yaw=&pitch=&expr=e_open&wind=&light=&low=1&dpr=&rest=1`，yaw 负数是看她的左侧，`rest=1` 是静止的 A 字姿势；`shot=1` 时时间不走，由脚本调 `fl.tick(秒)`。
- `load.js`：取压缩包，把 16 位整数的位置和形变展开成米。
- `wear.js`：衣服。载入、显示、隐藏被罩住的身体面。
- `toon.js`：渲染。材质表 `MATERIALS`、绘制顺序 `ORDER`、着色器都在里面。颜色都是原图取的 sRGB 数值，亮暗用 mix。
- `motion.js`：身体动作。每个动作是 `ACTIONS` 里的一个函数，给出那一刻的姿势参数，解算、过渡、修正形变、前臂扭转都自动做。
- `hair.js`：头发物理。手感在顶部 `TUNE`（`lockFollow` 是短鬓跟着长鬓走的程度），每束的软硬在 `hair/bones.json`；身体碰撞体在 `tools/export.py` 顶部的 `COLLIDERS`：两端跟着骨头，粗细导出时按衣服和皮肤现量。
- `tools/shoot.mjs`：出图到 `out/`。`body refbody poses walk bodyspin page perf` 是全身，`ref angles spin shake wind` 是头；不带参数做全身那几样。
- `tools/check.mjs`：验收动作（脚滑、腿够不着、头发穿进身体）。`tools/peek.mjs`：随手看图。
- `tools/facemap.py`：画脸影阈值图 `models/face_shadow.bin`（python 用 `D:/apps/freecad/bin/python.exe`）。`tools/lights.mjs` `tools/closeup.mjs`：不同灯位、近看鼻口。

## 灯和影子
`toon.setLight(向量)` 是世界空间、指向灯的方向，放进游戏时用场景的主光，不要按镜头算。身体的影子有两种：代理法线分的亮暗（阈值 `uTermBody`，越小影子越少），和屏幕空间投影（袖口、裤口往皮肤上投 36 毫米，手和胳膊往衣服上投 16 毫米，距离在 `castOf` 的第一个参数）。脖子上段和头用同一套式子，改一边要改两边。

## 线宽
近看按世界宽 `uLineWorld`，远看不低于画面高的 `lineMin`（千分之 1.7），最粗到世界宽的 2.2 倍。

## 加动作
在 `ACTIONS` 加一个函数并在 index.html 的下拉里加一项。`hip` 骨盆位移（米），`hipR sp ch nk hd` 骨盆、腰、胸、脖子、头的俯仰、转、歪（度），`foot` 脚的位置和抬跟角度（腿自动解），`arm` 用角度（`hang`）或给手腕目标 `to`、肘朝向 `pole`、手指朝向 `al`、手背朝向 `bk`。一律按左边写，右边自动镜像。带 `dur` 的播完回到站立；带 `out` 的（坐下）换别的动作时先播收尾（站起来）再接下一个。

换身体不用改动作：手腕目标以臂长为单位、离肩关节算，骨盆和脚的位移按腿长缩放。坐姿也不写死：`body.measure()` 按骨架和网格量出凳面高（膝窝高）、凳子前后位置（前缘在大腿正中）、骨盆和手的位置，存在 `SEAT`、`SIT`。`SIT` 里能调的是骨盆前倾 `pitch`、凳沿位置 `edge`、手离腿面 `hand`、手的前后 `reach`。

检查动作：`node tools/shoot.mjs frames` 每个动作出正面、侧面各 6 帧到 `tmp/f_*.png`，竖线是重心，绿色表示落在脚或凳面上（走路单脚时变红正常）；`A=sit,stand` 只出指定的几个。

## 衣服
- 网页里：`fl.wardrobe.list` 有哪些，`await fl.wardrobe.set(['basetop','baseshorts'])` 换整套，`await fl.wardrobe.wear('basetop', false)` 脱一件。地址参数 `wear=名字,名字`。
- 上装和下装没都穿上时，身体整个不显示，只留头和穿着的衣服。`form` 材质（人台的躯干和胯）只在导出时用来算遮挡，一个面都不写进 glb。日志里“没被衣服罩住的 N 点”就是会露洞的地方。
- 被罩住的皮肤：导出时每件衣服算一份“身体每点罩进去多深”。网页里罩进 18 毫米以上的面不画，浅的往后让、收细一点。
- 加一件：Blender 里做成单独的物体，和身体同一套骨架，材质用规范第 6 节的名字，blend 路径加进 `export.py` 的 `WEAR_BLENDS`。衣服名取第一种布料材质，想自己起名就给物体加自定义属性 `wear`。穿在哪（top / bottom / extra / feet）在 `SLOT`。布料颜色在 `toon.js` 的 `MATERIALS` 加一行 `kind: 'cloth'`。
- 网格属性：`_ON`（平滑法线 × 粗细）描边，`_SB` 明暗偏置（0.5 中性，衣服内侧 .32），`_BK` 描边后推，`_PN` 代理法线，都可以缺。有“名字”和“名字_正式”两个物体时，低面版用前者、正式版用后者；只有一个而且带细分修改器时，正式版自动细分一档。
- 袖子跟 `uaswL/R`（去掉八成自转的上臂）走，导出时自动把布料上 uarm 的权重换过去，胳膊内旋时袖子不会拧。

## 指甲和身体细线
材质 `nail` 自动用偏粉的亮暗色，导出时沿甲边加一圈细线（`nailline`，宽 0.5 毫米）；模型自己在甲边画了 mline 就不加。身体上的 mline 导出后叫 `bodyline`，只从正面看得见，膝窝那两笔在膝弯超过 32 度时收掉。膝、肘附近的描边多往后推（`JOINT_BK`），弯起来时褶里不冒短线。

## 加新骨链（裙摆、蝴蝶结）
在 bones.json 的 `chains` 里照样加一条，网格权重刷到同名骨骼。物理按父骨骼的空间计算，父骨骼不是 head 的链另建一个实例：`createHair(root, json, { parent: 'hips' })`，每帧各自 `update(dt)`。
