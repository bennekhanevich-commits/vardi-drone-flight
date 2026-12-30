// Offline support. Photos and scan data come from the saved copy first; code comes from the network first.
const NAME='vardi-'+new URL(location).searchParams.get('v'),ROOT=new URL('./',location).href;
self.addEventListener('install',()=>self.skipWaiting());
self.addEventListener('activate',e=>e.waitUntil((async()=>{for(const k of await caches.keys())if(k.startsWith('vardi-')&&k!==NAME)await caches.delete(k);await clients.claim()})()));
const lib=u=>/^https:\/\/(cdnjs\.cloudflare\.com|fonts\.(googleapis|gstatic)\.com)\//.test(u);
self.addEventListener('fetch',e=>{const q=e.request,u=q.url;if(q.method!=='GET'||!(u.startsWith(ROOT)||lib(u)))return;
  const data=lib(u)||/\.(jpg|json)$/.test(new URL(u).pathname);
  e.respondWith((async()=>{const c=await caches.open(NAME),old=await c.match(q,{ignoreVary:true});if(data&&old)return old;
    const net=fetch(q).then(r=>{if(r.ok)e.waitUntil(c.put(q,r.clone()).catch(()=>{}));return r});
    if(!old)return net;
    // a slow connection should not hold up a saved app
    return Promise.race([net.then(r=>r.ok?r:old),new Promise(r=>setTimeout(r,3000,old))]).catch(()=>old)})())});
