#!/bin/bash
cd /g/Firelily_game/model3d/body2
bash steps/run.sh 11 348:臂 352:臂:t 364:掌:t 368:分离:t -- 顶近:t 侧近:f
bash steps/run.sh 12 384:方块顶:t 392:两刀侧:f 408:细分顶:t 416:指顶 424:指侧 436:指侧2 -- 顶全:t 侧全:f
bash steps/run.sh 13 "-734:圈 甲顶" "-741:圈 甲斜" "-760:甲顶" "-768:甲斜" "-778:甲侧" "-785:细线 甲侧" -- "细 甲顶" "细 甲侧" "细 甲斜" 顶全:t 侧全:f
bash steps/run.sh 14 444:复制:t 460:摆:t 476:指根1 480:指根2 488:正对 492:顶全:t -- 顶全:t 侧全:f
bash steps/run.sh 15 496:放:t 500:两圈:t 532:拇指口:f 540:斜 548:顶:t -- 顶全:t 侧全:f
bash steps/run.sh 16 552:顶:t 560:斜侧 568:顶:t 576:斜侧 592:顶:t -- 顶全:t 侧全:f 掌心 细掌心
bash steps/run.sh 17 604:横圈:t 612:6刀 636:K顶:t 648:K底 664:接斜 -- 顶全:t 侧全:f 接底 细顶 细底
bash steps/run.sh 18 668:斜 680:侧:f 692:底 704:背侧 716:斜背 -- 顶全:t 侧全:f
bash steps/run.sh 19 720:加圈:t 728:侧近:f 744:侧近:f 752:斜背 760:斜背2 -- 顶全:t 侧全:f
bash steps/run.sh 20 764:顶:t 772:斜 796:掌 812:端 828:虎口 832:顶2:t -- 顶全:t 侧全:f
bash steps/run.sh 21 840:顶:t 848:斜 860:侧:f 872:斜2 880:后斜 -- 顶全:t 侧全:f
export PYTHONUTF8=1
timeout 110 D:/apps/blender/blender.exe -b --factory-startup --python-exit-code 1 --python G:/Firelily_game/model3d/body2/steps/toon.py -- 21 2>&1 | grep -E 'Error|error|File|line'
D:/apps/freecad/bin/python.exe steps/toonsheet.py 21; D:/apps/freecad/bin/python.exe steps/six.py 21 细顶:t 细底 细侧:f 细端 细指 细虎口
