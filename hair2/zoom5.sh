cd /g/Firelily_game/model3d/hair2
Z='fl.camera.zoom=2;fl.camera.updateProjectionMatrix();fl.camera.lookAt(0,1.38,0);fl.tick(0)'
timeout 60 node web2/tools/peek.mjs tmp/z.png 900 700 2 "[[\"view=face&rest=1&dpr=2&yaw=0\",\"fl.setCam(150,3,fl.fitDist());$Z\"],[\"view=face&rest=1&dpr=2&yaw=0\",\"fl.setCam(180,3,fl.fitDist());$Z\"]]"
