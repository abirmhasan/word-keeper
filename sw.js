// Saves the whole dictionary on the phone, so the app opens with no connection.
const C='wk-4',F=['./','manifest.json','icon.png','index.json','words.txt','pool.json','course.json','exercises.json','add.json','word-smart-pack.json','bn.json'];
self.addEventListener('install',e=>e.waitUntil(caches.open(C).then(c=>c.addAll(F)).then(()=>self.skipWaiting())));
self.addEventListener('activate',e=>e.waitUntil(self.clients.claim().then(async()=>{for(const k of await caches.keys())if(k.startsWith('wk-')&&k!==C)await caches.delete(k);const c=await caches.open(C);for(const r of await c.keys())if(r.url.includes('api.github.com'))await c.delete(r);const n=(await (await c.match('index.json')).json()).b.length;
  for(let i=0;i<n;i++){const u='d'+i+'.json';if(!await c.match(u))await c.add(u).catch(()=>{})}})));
self.addEventListener('fetch',e=>{if(e.request.method!=='GET'||new URL(e.request.url).hostname==='api.github.com')return;const page=e.request.mode==='navigate';
  e.respondWith((async()=>{const c=await caches.open(C),h=await c.match(page?'./':e.request);if(h&&!page)return h;
    try{const r=await fetch(page?new Request(e.request.url,{cache:'no-cache'}):e.request);if(r.ok||r.type==='opaque')c.put(page?'./':e.request,r.clone());return r}catch(x){if(h)return h;throw x}})())});
