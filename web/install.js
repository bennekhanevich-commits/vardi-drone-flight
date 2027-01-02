// Install button and offline copy. Only on the web page: not in the single file, not inside Claude.
(()=>{const V=3; // raise when a photo or scan file changes, so phones fetch it again
const $=i=>document.getElementById(i);if(!('serviceWorker'in navigator)||!window.caches||!/^https?:$/.test(location.protocol)||window.claude)return;
navigator.serviceWorker.register('sw.js?v='+V).catch(e=>console.error(e));
const app=matchMedia('(display-mode:standalone)').matches||navigator.standalone;let ask=null;
const show=()=>{$('inst').hidden=!ask||app;$('app').hidden=$('inst').hidden&&$('off').hidden};
addEventListener('beforeinstallprompt',e=>{e.preventDefault();ask=e;show()});
addEventListener('appinstalled',()=>{ask=null;show()});
$('inst').onclick=async()=>{const e=ask;ask=null;await e.prompt();const r=await e.userChoice;if(r.outcome!=='accepted')ask=e;show()};
const seq=(n,f)=>Array.from({length:n},(_,i)=>f(i));
function files(){const f=window.__sim.face,p=f===1536?'m':'t',s=f===1024?'s':'';return['./','index.html','drones.js','photo.js','sim.js','install.js','manifest.webmanifest','icon-192.png','mesh.json','route.json',...seq(6,i=>'tex'+i+'.jpg'),...['geo2','chairs','tables','carts','foot','tour'].map(n=>'ph/'+n+'.json'),...seq(57,i=>'ph/'+p+i+s+'.jpg'),'f3/level.json',...seq(6,i=>'f3/tex'+i+'.jpg'),'hd/index.json',...seq(8,i=>'hd/b'+i+'.json'),...seq(8,i=>'hd/g'+i+'.json'),...(f===2048?seq(61,i=>'hd/t'+i+'.jpg'):[]),
  ...performance.getEntriesByType('resource').map(r=>r.name).filter(u=>/^https:\/\/(cdnjs\.cloudflare\.com|fonts\.(googleapis|gstatic)\.com)\//.test(u))]}
const mb=()=>({2048:196,1536:119,1024:80})[window.__sim.face],b=$('off'),key='vardi-offline',done=()=>{b.textContent='Saved offline ✓';b.disabled=true};
b.onclick=async()=>{b.disabled=true;try{navigator.storage?.persist?.();const c=await caches.open('vardi-'+V),L=[...new Set(files())];let n=0,i=0;
  await Promise.all([0,1,2,3].map(async()=>{while(i<L.length){const u=L[i++];if(!await c.match(u)){try{const r=await fetch(u);if(!r.ok)throw Error(u+' '+r.status);await c.put(u,r)}catch(e){if(!/fonts\./.test(u))throw e}}b.textContent='Saving… '+Math.round(++n/L.length*100)+'%'}}));localStorage.setItem(key,V);done()}
  catch(e){console.error(e);b.disabled=false;b.textContent=e.name==='QuotaExceededError'?'Not enough space. Try again':'Stopped. Tap to continue'}};
const w=setInterval(()=>{if(!window.__sim)return;clearInterval(w);let v=null;try{v=localStorage.getItem(key)}catch{}b.hidden=false;v==V?done():b.textContent='Save offline, '+mb()+' MB';show()},200)})();
