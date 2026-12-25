// Lưu app để chạy khi mất mạng. precache.js do tools/build.mjs tạo ra: `core` là phần phải có mới mở được app, `files` là mã nội dung của mọi file.
// Mỗi file lưu dưới tên kèm mã nội dung, nên khi có bản mới chỉ tải lại những file đã đổi.
importScripts('precache.js');
const { core, files } = self.PRECACHE;
const CACHE = 'tap-dung';
const SCOPE = self.registration.scope;

const keyOf = path => `${SCOPE}${path}?v=${files[path]}`;
const pathOf = url => url.slice(SCOPE.length).replace(/[?#].*$/, '') || 'index.html';

async function hashOf(buffer) {
  const digest = new Uint8Array(await crypto.subtle.digest('SHA-256', buffer));
  return [...digest.subarray(0, 6)].map(byte => byte.toString(16).padStart(2, '0')).join('');
}

/** Tải một file, chỉ lưu khi đúng mã. Máy chủ có thể còn trả bản cũ ngay sau khi cập nhật. */
async function fetchAndSave(path) {
  const response = await fetch(new Request(path, { cache: 'no-cache' }));
  if (!response.ok) return response;
  const isRight = await hashOf(await response.clone().arrayBuffer()) === files[path];
  if (isRight) await (await caches.open(CACHE)).put(keyOf(path), response.clone());
  return response;
}

async function missingFrom(paths) {
  const saved = new Set((await (await caches.open(CACHE)).keys()).map(request => request.url));
  return paths.filter(path => !saved.has(keyOf(path)));
}

self.addEventListener('install', event => {
  const saveCore = async () => {
    await Promise.all((await missingFrom(core)).map(fetchAndSave));
    const missing = await missingFrom(core);
    if (missing.length) throw new Error(`Chưa tải được ${missing.join(', ')}`);
    await self.skipWaiting();
  };
  event.waitUntil(saveCore());
});

self.addEventListener('activate', event => {
  const cleanUp = async () => {
    await Promise.all((await caches.keys()).filter(name => name.startsWith(`${CACHE}-`)).map(name => caches.delete(name)));
    const cache = await caches.open(CACHE), wanted = new Set(Object.keys(files).map(keyOf));
    await Promise.all((await cache.keys()).filter(request => !wanted.has(request.url)).map(request => cache.delete(request)));
    await self.clients.claim();
  };
  event.waitUntil(cleanUp());
});

self.addEventListener('fetch', event => {
  const { request } = event;
  if (request.method !== 'GET' || !request.url.startsWith(SCOPE)) return;
  const path = pathOf(request.url);
  if (!Object.hasOwn(files, path)) return;
  event.respondWith(caches.open(CACHE).then(cache => cache.match(keyOf(path))).then(saved => saved ?? fetchAndSave(path)));
});

self.addEventListener('message', event => {
  if (event.data !== 'missing') return;
  const paths = Object.keys(files);
  event.waitUntil(missingFrom(paths).then(missing => event.ports[0].postMessage({ missing, total: paths.length })));
});
