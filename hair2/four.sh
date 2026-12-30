cd /g/Firelily_game/model3d/hair2
P='fl.ctl.target.set(0,1.45,0.01);'
C='const c=(y,p,z,w)=>{fl.setCam(y,p,fl.fitDist());fl.camera.zoom=z;fl.camera.updateProjectionMatrix();fl.camera.position.y+=w;fl.tick(0)};'
[ -n "$2" ] && Q="$2" || Q='low=0'
i=0; for a in "0,2" "-35,3" "-90,2" "-140,4"; do n=(正 半侧 侧 后半侧); timeout 60 node web2/tools/peek.mjs "$1/头部_${n[$i]}.png" 1000 1000 1 "[[\"view=face&rest=1&dpr=2&$Q\",\"${C}c($a,1.32,.015)\"]]"; i=$((i+1)); done
