// Works with no signal. Saved data answers first. Pages and code get 3.5 seconds of network, then the saved copy, so one bar of signal never freezes the app.
const C = 'rockfinder-40', P = 'rfphotos-1', CORE = ['./', 'app.js', 'art.js', 'site.js', 'lib/d3.min.js', 'lib/topojson-client.min.js', 'data/guide.json', 'data/species.json', 'data/minerals.json', 'data/rocks.json', 'data/alias.json', 'data/places.json', 'data/photos.json', 'data/lang.json', 'pages.css', 'manifest.webmanifest', 'icon-192.png'], BIG = ['data/genera.json', 'data/fgrid.json', 'data/surveys.json', 'data/rock.json', 'data/land.json', 'data/gmore.json', 'data/provinces.json', 'data/kids.json', 'data/towns.json', 'data/counties-10m.json', 'data/countries-50m.json'];
self.addEventListener('install', e => e.waitUntil(caches.open(C).then(c => c.addAll(CORE.map(u => new Request(u, { cache: 'reload' }))).then(() => Promise.all(BIG.map(u => c.add(new Request(u, { cache: 'reload' })).catch(() => { }))))).then(() => self.skipWaiting())));
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(k => Promise.all(k.filter(x => x.startsWith('rockfinder-') && x !== C).map(x => caches.delete(x)))).then(() => self.clients.claim())));
const saved = r => caches.match(r, { ignoreSearch: true });
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url); if (e.request.method !== 'GET') return;
  if (/(^|\.)wikimedia\.org$/.test(u.hostname) && e.request.destination === 'image') { e.respondWith(caches.open(P).then(c => c.match(u.href)).then(r => r || fetch(e.request))); return; }
  if (u.origin !== location.origin || /\.mp4$/.test(u.pathname)) return;
  const net = () => fetch(e.request).then(r => { if (r.ok) { const k = r.clone(); caches.open(C).then(c => c.put(e.request, k)); } return r; });
  if (/\/(data|lib)\//.test(u.pathname)) { e.respondWith(saved(e.request).then(r => r || net())); return; }
  e.respondWith((async () => { const n = net(), old = saved(e.request); n.catch(() => { }); try { return await Promise.race([n, new Promise((ok, no) => setTimeout(no, 3500))]); } catch { return (await old) || (await n.catch(() => null)) || (e.request.mode === 'navigate' ? await caches.match('./') : null) || Response.error(); } })());
});
