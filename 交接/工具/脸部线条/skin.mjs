import { pathToFileURL } from 'node:url'; import fs from 'node:fs'; const W='G:/Firelily_game/model3d/web/dev';
const {serve}=await import(pathToFileURL(W+'/tools/serve.mjs').href), {browser}=await import(pathToFileURL(W+'/tools/cdp.mjs').href);
const s=await serve(0), b=await browser(); 
for (const low of ['','&low=1']) { const p=await b.page(`http://127.0.0.1:${s.address().port}/?shot=1&view=face&rest=1&gaze=0,0${low}`,300,300);
const r=await p.ev(`(()=>{const T=fl.THREE;let M;fl.scene.traverse(m=>{if(m.isMesh&&!m.userData.layer&&m.material===fl.toon.materials.face)M=m});const g=M.geometry,G=new T.BufferGeometry();G.setAttribute('position',g.attributes.position);G.setIndex(g.index);const F=new T.Mesh(G,new T.MeshBasicMaterial({side:2})),R=new T.Raycaster(),o=[];
for(let x=.070;x<=.0971;x+=.0015)for(let y=1.396;y<=1.4261;y+=.002){R.set(new T.Vector3(x,y,.5),new T.Vector3(0,0,-1));const h=R.intersectObject(F)[0];if(h&&h.point.z>.05)o.push([x,y,h.point.z,Math.abs(h.face.normal.z)])}return JSON.stringify([o,g.attributes._bk.array.constructor.name,g.attributes._bk.normalized])})()`);
fs.writeFileSync('skin'+(low?'_low':'')+'.json',r); } process.exit(0);
