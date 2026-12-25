// Lưu toàn bộ app để chạy offline. precache.js do tools/build.mjs tạo ra, gồm danh sách file và mã phiên bản.
importScripts('precache.js');
const { version, files } = self.PRECACHE;
const PREFIX = 'tap-dung';
const CACHE = `${PREFIX}-${version}`;

self.addEventListener('install', event => {
  self.skipWaiting();
  event.waitUntil(caches.open(CACHE).then(cache => cache.addAll(files.map(file => new Request(file, { cache: 'reload' })))));
});

self.addEventListener('activate', event => {
  const cleanUp = async () => {
    const old = (await caches.keys()).filter(name => name.startsWith(PREFIX) && name !== CACHE);
    await Promise.all(old.map(name => caches.delete(name)));
    await self.clients.claim();
  };
  event.waitUntil(cleanUp());
});

// Mỗi phiên bản có bộ nhớ riêng, nên các file luôn khớp nhau.
self.addEventListener('fetch', event => {
  const { request } = event;
  if (request.method !== 'GET' || !request.url.startsWith(self.registration.scope)) return;
  event.respondWith(caches.open(CACHE)
    .then(cache => cache.match(request, { ignoreSearch: true, ignoreVary: true }))
    .then(saved => saved ?? fetch(request)));
});
