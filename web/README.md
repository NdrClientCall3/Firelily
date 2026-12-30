# 火莉莉（网页版，全身）

现状（2026-12-30）：新身体、新头发，两套衣服（水手服、短袖短裤），电脑用正式版，手机自动用低面版。旧身体那版备份在 `定稿备份/web_旧身体版/`。`dev/` 是改动时用的副本，页面在 http://127.0.0.1:8130/dev/ ，改好再整套换过来。

启动：`node G:/Firelily_game/model3d/web/tools/serve.mjs`，然后打开 http://127.0.0.1:8130/ 。手机同一局域网看：命令后面加 `--lan`，用电脑的局域网地址打开。不能直接双击 index.html。

## 重新导出
头、头发、身体或 rig 有改动后，重跑这一条（约 15 秒，后面加 `high` 或 `low` 只出一份）：

`D:/apps/blender/blender.exe -b --factory-startup --python G:/Firelily_game/model3d/web/tools/export.py`

读这些（只读）：
- 头和身体：`body3/火莉莉_身体_已绑定.blend`（文件里自带接好的头），骨架、修正形变、手势、坐姿的手在 `body3/bind/`。
- 头发：`hair2/火莉莉_头发.blend`、`hair2/bones.json`。正式版读集合“头发”，低面版读“头发_低面”。
- 衣服：`clothes/火莉莉_衣服_已绑定.blend`、`outfit.json`、`cloth_bones.json`。成对的物体，正式版读 `名字_正式`，低面版读 `名字`。
- `clothes/web/` 里的 `hair.js`、`sit.js` 有更新时，要手动复制到本目录。

写到 `models/`：`firelily.glb`（头、头发、身体）、`firelily_low.glb`（手机），衣服每件一个 `wear/名字.glb`（低面版加 `_low`），各自带 `.gz`（网页优先取这份），还有 `wear.json`、`rig.json`、`correctives.json`、`bones.json`（头发）、`cloth_bones.json`（裙摆、飘带、领后片）。身体和衣服必须同一次导出，点的次序才对得上。`face_shadow.bin`、`face_radius.bin` 不由它生成，脸型变了才重算（`tools/facemap.py`、`head2/steps/face_radius.py`）。

脖子接缝那行的偏差应在 0.5 毫米以内。缺属性时自动用后备算法，日志里会写。想用别的副本试导：环境变量 `FL_HEAD`、`FL_BODY`、`FL_RIG`、`FL_BIND`（放 correctives.json 和 tmp/ 的文件夹）、`FL_WEAR`（衣服 blend，分号隔开）。

## 文件
- `index.html` `viewer.js`：页面。截图参数 `?shot=1&view=full|upper|face|hand&act=idle&at=秒&yaw=&pitch=&expr=e_open&wind=&light=&low=1&dpr=&rest=1`，yaw 负数是看她的左侧，`rest=1` 是静止的 A 字姿势；`shot=1` 时时间不走，由脚本调 `fl.tick(秒)`。
- `load.js`：取压缩包，把 16 位整数的位置和形变展开成米。
- `face.js`：表情、视线、眨眼、口型。表情表 `FACES` 直接改数字。没手动选表情时，用动作自带的（`ACTIONS` 里的 `face`）；`gaze: 'you'` 一直看镜头，`'ahead'` 看前方。默认打开「看着我」（`S.look`，用户 2026-12-30 要求）：鼠标在动看鼠标，停三秒看镜头；关掉以后眼睛和头只朝她自己的前方。
- `wear.js`：衣服。载入、显示、隐藏被罩住的身体面。
- `toon.js`：渲染。材质表 `MATERIALS`、绘制顺序 `ORDER`、着色器都在里面。颜色都是原图取的 sRGB 数值，亮暗用 mix。
- `motion.js`：身体动作。每个动作是 `ACTIONS` 里的一个函数，给出那一刻的姿势参数，解算、过渡、修正形变、前臂扭转都自动做。
- `sit.js`：坐下时裙子和短裤的四个形变各占多少，只看骨盆高度和大腿角度。
- `hair.js`：头发和裙摆的物理。手感在顶部 `TUNE`，每束的软硬在 `hair2/bones.json`、`clothes/cloth_bones.json`；身体碰撞体在 `tools/export.py` 顶部的 `COLLIDERS`：两端跟着骨头，粗细导出时按衣服和皮肤现量。
- `tools/shoot.mjs`：出图到 `out/`。`body refbody poses walk bodyspin page perf` 是全身，`ref angles spin shake wind` 是头，`set` 是两套衣服加头部的 21 张单张大图，`clips` 是四段录像（约两分钟）；不带参数做全身那几样。
- `tools/check.mjs`：验收动作（脚滑、腿够不着、头发穿进身体）。`tools/peek.mjs`：随手看图。`tools/far.mjs`：远机位连拍脸部。
- `tools/facemap.py`：画脸影阈值图 `models/face_shadow.bin`（python 用 `D:/apps/freecad/bin/python.exe`）。`tools/lights.mjs` `tools/closeup.mjs`：不同灯位、近看鼻口。

## 灯和影子
`toon.setLight(向量)` 是世界空间、指向灯的方向。页面里镜头在正面 25 度以内时灯不动，再往侧后转，灯的水平方向平滑跟着镜头走（`viewer.js` 的 `light()`），背面也以亮面为主；灯光滑条照样有效。脸另用一盏固定的灯（`setLight(身体的灯, 脸的灯)`），鼻影和脸影才不会随镜头在脸上挪；放进游戏时也要照这个做，不然背面会整片发暗。

身体的影子有两种：代理法线分的亮暗（阈值 `uTermBody`，越小影子越少），和屏幕空间投影 `castOf`。袖口、裤口、裙摆往胳膊腿上投的影中间深、两侧浅，下缘是一道弧；手和胳膊往衣服上也投影，鞋袜、领子、蝴蝶结这种小件不接。脖子上段和头用同一套式子，改一边要改两边。

## 线宽
近看按世界宽 `uLineWorld`，远看不低于画面高的 `lineMin`（千分之 1.7），最粗到世界宽的 2.2 倍。裙子的线细一档（`lineW: .72`），粗了会被贴着的下一片褶挡断。描边壳的后推量 = `_BK`² × `lineBack`，`_BK` 导出时除以 4。

## 镜头
左键转、滚轮缩放、中键（右键、双指）拖动平移，「复位」回到当前镜头的默认位置和角度。仰视按 `lowY`、`maxPolar` 放开：全身能低到贴地，上半身约 17 度，脸约 35 度；只挡住贴近裙底往上看的那一段（模型那里也是空的）。

## 加动作
在 `ACTIONS` 加一个函数并在 index.html 的下拉里加一项。`hip` 骨盆位移（米），`hipR sp ch nk hd` 骨盆、腰、胸、脖子、头的俯仰、转、歪（度），`foot` 脚的位置和抬跟角度（腿自动解），`arm` 用角度（`hang`）或给手腕目标 `to`、肘朝向 `pole`、手指朝向 `al`、手背朝向 `bk`。一律按左边写，右边自动镜像。带 `dur` 的播完回到站立；带 `out` 的（坐下）换别的动作时先播收尾（站起来）再接下一个。

换身体不用改动作：手腕目标以臂长为单位、离肩关节算，骨盆和脚的位移按腿长缩放。坐姿的几个数在 `motion.js` 的 `SIT`：骨盆前倾 4 度、大腿相对骨盆 94 度、髋关节比凳面高 69 毫米（和 `body3/bind/说明.md` 配套，改了坐面就不平）；凳子大小和前后由 `body.measure()` 量，存在 `SEAT`。穿裙子时凳子加宽，手放到裙面上、拇指收到掌侧（`SITUP`、`SITTH`）。待机两式轮换，默认重心在左腿。走着要坐会先收步站稳。

检查动作：`node tools/shoot.mjs frames` 每个动作出正面、侧面各 6 帧到 `tmp/f_*.png`，竖线是重心，绿色表示落在脚或凳面上（走路单脚时变红正常）；`A=sit,stand` 只出指定的几个。

## 衣服
- 网页里：`fl.wardrobe.list` 有哪些，`await fl.wardrobe.set(['basetop','baseshorts'])` 换整套，`await fl.wardrobe.wear('basetop', false)` 脱一件。地址参数 `wear=名字,名字`。
- 上装和下装没都穿上时，身体整个不显示，只留头和穿着的衣服。`form` 材质（人台的躯干和胯）只在导出时用来算遮挡，一个面都不写进 glb。日志里“没被衣服罩住的 N 点”就是会露洞的地方。
- 被罩住的皮肤：导出时每件衣服算一份“身体每点罩进去多深”。网页里罩进 42 毫米以上的面不画，浅的往后让、收细一点。
- 哪些物体算哪件：`clothes/outfit.json` 的清单，或物体自定义属性 `wear`。件穿在哪（top / bottom / feet / extra）在 `export.py` 的 `SLOT`，同一处只能穿一件；整套在 `SETS`，件齐了页面上才出现“衣服”下拉。裙子和打底裤是同一件，没有单独脱的办法。
- 鞋袜的 `lift_m`：穿着时整个人抬高这么多，凳子跟着高，脱掉放回去。
- 做衣服时的预览材质名在 `ALIAS` 里对到网页材质名；颜色在 `toon.js` 的 `MATERIALS`。颜色属性 `Col`（sRGB）乘在布料颜色上，鞋底用它。
- 皮肤的点属性 `_BL`（0 到 1）是红晕：手指、关节、脚趾、脚掌、脚跟。
- 网格属性：`_ON`（平滑法线 × 粗细）描边，`_SB` 明暗偏置（0.5 中性，衣服内侧 .32），`_BK` 描边后推，`_PN` 代理法线，都可以缺。有“名字”和“名字_正式”两个物体时，低面版用前者、正式版用后者；只有一个而且带细分修改器时，正式版自动细分一档。
- 袖子跟 `uaswL/R`（去掉八成自转的上臂）走，导出时自动把布料上 uarm 的权重换过去，胳膊内旋时袖子不会拧。

## 指甲和身体细线
材质 `nail` 自动用偏粉的亮暗色，导出时沿甲边加一圈细线（`nailline`，宽 0.5 毫米）；模型自己在甲边画了 mline 就不加。身体上的 mline 导出后叫 `bodyline`，只从正面看得见，膝窝那两笔在膝弯超过 32 度时收掉。膝、肘附近的描边多往后推（`JOINT_BK`），弯起来时褶里不冒短线。

## 加新骨链（裙摆、蝴蝶结）
头发的链在 `hair2/bones.json`，衣服的链在 `clothes/cloth_bones.json`，`chains` 里照样加一条，网格权重刷到同名骨骼，重新导出。现有三个实例：头发跟 head，裙摆跟 hips，飘带和领后片跟 chest。物理按父骨骼的空间计算，父骨骼不是 head 的链另建一个实例：`createHair(root, json, { parent: 'hips' })`，每帧各自 `update(dt)`。

## 头发和脸的渲染
- 头发顶点属性（`hair2` 的 blend 里算好，导出只读）：`_HA` = inner 里层、under 背面、v 沿发缕、q 缝以下 0~1；`_HB` = side 影子靠哪边、sw 影子宽、ao、bang；`_HC` = open、rid。影子顺着发缕走，光斑钉在头发上。重做头发 `bash hair2/go.sh`。
- **五官没有任何随镜头变形、收窄、藏起来的处理，也不要再加**（用户 2026-12-30：眼睛像贴图一样跟着镜头滑、侧脸突然消失，很怪）。侧脸时远处那只眼靠鼻梁自然挡住，和参考预设一样。虹膜、牙、舌用模板盖章，只画在眼眶和口里（`STAMP`）。载入时 `FIT` 对脸部零件做一次固定修整（睫毛外梢贴回皮肤、嘴线收进唇缝、唇缝补线宽、鼻嘴中线的描边往后推），只看模型位置，不看镜头；以后重新导出模型也会自动套上。

## 几处专门的处理
- `form`（人台的躯干和胯）不写进网页。上臂离肩关节 90 毫米以外、大腿高 0.72 米以下按皮肤导出（`export.py` 的 `ARM_CUT`、`THIGH_Y`）。
- 飘带在导出时加了限位（`TIE`：往里最多摆 5 度），裙摆参数照 `cloth_bones.json`。
- 坐下时裙子的明暗改按布面实际朝向算（`uPnMix`），大腿往后让一点（`uSitBack`）。
- 短裤裆部的描边和缝线条在导出时去掉（`export.py`），只留裤脚分叉。

## 坐姿
两膝中心各离中线 5 厘米，中间留一指宽，脚和胯同宽（`motion.js` 的 sit）。裙子的坐姿形变原来按并拢的腿模拟，载入时由 `sit.js` 的 `widenSit` 按 `KNEE` 放宽；改腿位要一起改。凳子是 `viewer.js` 的 `makeSeat`，尺寸由身体量。

## 单文件版
`node tools/pack.mjs [输出.html]` 把代码、模型压进一个 HTML（约 11.5 MB），双击就能开，不联网、不用起服务。改过网页或模型后要重新打包。现在这份在 `model3d/火莉莉.html`。

## 载入
加载画面是 index.html 的 `#load`，进度由 viewer.js 的 `loading()` 推。载入的大头是编着色器，`toon.precompile` 让显卡并行编；`checkShaderErrors` 平时关着，看着色器报错加 `?debug=1`。
