// Network first for the app, so updates show up right away; pictures are kept after the first load.
const CACHE='banterly-v63';
self.addEventListener('install',e=>self.skipWaiting());
self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));
self.addEventListener('fetch',e=>{
  const r=e.request;if(r.method!=='GET')return;const u=new URL(r.url);
  if(u.hostname==='d8j0ntlcm91z4.cloudfront.net'||u.hostname==='d2ol7oe51mr4n9.cloudfront.net'){
    e.respondWith(caches.match(r).then(m=>m||fetch(r).then(res=>{const c=res.clone();caches.open(CACHE).then(k=>k.put(r,c));return res})));return}
  const voice=u.hostname==='chamanutrition-cpu.github.io'&&u.pathname.startsWith('/nobodytoldlarry-automation/english/');
  if(u.origin!==location.origin&&!voice)return;
  const fresh=r.mode==='navigate'||/\.(html|js|json|webmanifest)$/.test(u.pathname)||u.pathname.endsWith('/');
  e.respondWith(fetch(r,fresh?{cache:'no-cache'}:undefined).then(res=>{if(res.ok){const c=res.clone();caches.open(CACHE).then(k=>k.put(r,c))}return res}).catch(()=>caches.match(r).then(m=>m||caches.match('./'))));
});
