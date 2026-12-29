// Keeps the whole game on the phone, so it starts without a network. web/build.sh writes in the name of this build and its files;
// a new build is fetched whole beside the old one and takes over at the next start.
const NAME = 'wyoming-@BUILD@';
const FILES = @FILES@;
addEventListener('install', e => e.waitUntil(caches.open(NAME).then(c => c.addAll(FILES.map(f => new Request(f, {cache: 'reload'}))))));
addEventListener('activate', e => e.waitUntil(caches.keys().then(all => Promise.all(all.filter(k => k.startsWith('wyoming-') && k !== NAME).map(k => caches.delete(k))))));
addEventListener('fetch', e => {
  if (e.request.method !== 'GET' || new URL(e.request.url).origin !== location.origin) return;
  e.respondWith(caches.open(NAME).then(c => c.match(e.request, {ignoreSearch: true})).then(r => r ?? fetch(e.request)));
});
