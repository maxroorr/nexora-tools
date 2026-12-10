// NEXORA Tools service worker: works offline for pages and tools you have opened before.
const C = 'nt-6.1.1';
self.addEventListener('install', e => { e.waitUntil(caches.open(C).then(c => c.addAll(['/', '/assets/nt.css?v=6.1.1', '/assets/nt.js?v=6.1.1', '/assets/nt-x.js?v=6.1.1', '/assets/nt-u.js?v=6.1.1', '/assets/icons.svg?v=6.1.1', '/assets/nexora-logo.png', '/search.json'])).then(() => self.skipWaiting())); });
self.addEventListener('activate', e => { e.waitUntil(caches.keys().then(k => Promise.all(k.filter(x => x !== C).map(x => caches.delete(x)))).then(() => self.clients.claim())); });
self.addEventListener('fetch', e => {
  const r = e.request, u = new URL(r.url);
  if (r.method !== 'GET' || u.origin !== location.origin) return;
  if (r.mode === 'navigate' || u.pathname.endsWith('.json')) {
    e.respondWith(fetch(r).then(res => { const cp = res.clone(); caches.open(C).then(c => c.put(r, cp)); return res; }).catch(() => caches.match(r).then(m => m || caches.match('/'))));
    return;
  }
  if (u.pathname.startsWith('/assets/')) {
    e.respondWith(caches.match(r).then(m => m || fetch(r).then(res => { if (res.ok && !u.pathname.includes('/lib/opencv') && !u.pathname.includes('ffmpeg')) { const cp = res.clone(); caches.open(C).then(c => c.put(r, cp)); } return res; })));
  }
});
