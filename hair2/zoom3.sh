cd /g/Firelily_game/model3d/hair2
Z='fl.camera.zoom=2.4;fl.camera.updateProjectionMatrix();fl.camera.lookAt(0,1.36,0);fl.tick(0)'
timeout 60 node web/tools/peek.mjs tmp/z.png 800 700 3 "[[\"view=face&rest=1&dpr=2&yaw=157&pitch=6\",\"$Z\"],[\"view=face&rest=1&dpr=2&yaw=-60&pitch=2\",\"$Z\"],[\"view=face&rest=1&dpr=2&yaw=95&pitch=0\",\"$Z\"]]"
