import { browser } from 'file:///G:/Firelily_game/model3d/web/tools/cdp.mjs'; import { serve } from 'file:///G:/Firelily_game/model3d/web/dev/tools/serve.mjs';
const s=await serve(0), b=await browser(), p=await b.page(null,900,640);
await p.send('Page.addScriptToEvaluateOnNewDocument',{source:`(()=>{const P=WebGL2RenderingContext.prototype,l=P.linkProgram;window.nlink=0;window.tl=[];P.linkProgram=function(x){window.nlink++;window.tl.push(performance.now()|0);return l.call(this,x)}})()`});
await p.go(`http://127.0.0.1:${s.address().port}/`);
console.log(await p.ev(`(()=>{const g=fl.renderer.info.programs;const k=g.map(x=>x.cacheKey);const by={};for(const x of g){const q=x.name;(by[q]??=[]).push(x)}
const out=['链接次数 '+nlink+' 程序数 '+g.length, JSON.stringify(Object.fromEntries(Object.entries(by).map(([a,b])=>[a,b.length])))];
const split=c=>c.split(',');const f=by.pre||[];const a=Object.values(by).find(v=>v.length>3);for(const v of Object.values(by)){for(let i=0;i<v.length;i++)for(let j=i+1;j<v.length;j++){const x=split(v[i].cacheKey),y=split(v[j].cacheKey);if(x.length!==y.length)continue;const d=x.map((t,n)=>t!==y[n]?n+':'+t.slice(0,24)+'≠'+y[n].slice(0,24):0).filter(Boolean);if(d.length<=2)out.push(v[i].name+' '+d.join(' | ')+' 用 '+v[i].usedTimes+','+v[j].usedTimes)}}
out.push('时间 '+tl.join(' '));return out.join('\\n').slice(0,5000)})()`)); await b.close(); process.exit(0);
