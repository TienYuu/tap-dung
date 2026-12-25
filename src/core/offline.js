/** Trang nằm trong khung của trang khác (bản xem thử). Ở đó không cài app được. */
const isEmbedded = (() => {
  try { return window.self !== window.top; } catch { return true; }
})();
const PARALLEL = 5, MAX_FAILURES = 4;

let installPrompt = null;
export const canInstall = () => Boolean(installPrompt);
export async function install() {
  const prompt = installPrompt;
  installPrompt = null;
  await prompt?.prompt();
}

/** Tình trạng lưu app vào máy. state: 'none' chưa rõ, 'saving' đang lưu, 'done' đã đủ, 'paused' còn thiếu. */
export const storage = { state: 'none', missing: 0, total: 1 };
let events = null;

function setStorage(changes) {
  Object.assign(storage, changes);
  events.onStorage();
}

/** Hỏi sw.js xem còn thiếu file nào. */
function askMissing() {
  return new Promise(resolve => {
    const { port1, port2 } = new MessageChannel();
    port1.onmessage = event => resolve(event.data);
    navigator.serviceWorker.controller.postMessage('missing', [port2]);
  });
}

/** Tải những file còn thiếu. sw.js giữ lại từng file khi nó đi qua, nên dừng giữa chừng thì lần sau tải tiếp. */
export async function download() {
  if (storage.state === 'saving' || !navigator.serviceWorker?.controller) return;
  const { missing, total } = await askMissing();
  if (!missing.length) { setStorage({ state: 'done', missing: 0, total }); return; }
  const isFirstTime = missing.length > total / 2;
  setStorage({ state: 'saving', missing: missing.length, total });
  let failures = 0;
  const work = async () => {
    while (missing.length && failures < MAX_FAILURES) {
      try { await (await fetch(missing.shift())).arrayBuffer(); failures = 0; } catch { failures++; }
      setStorage({ missing: missing.length });
    }
  };
  await Promise.all(Array.from({ length: PARALLEL }, work));
  const left = (await askMissing()).missing.length;
  setStorage({ state: left ? 'paused' : 'done', missing: left });
  if (!left && isFirstTime) events.onSaved();
}

/** onSaved: vừa lưu đủ để dùng khi mất mạng. onUpdated: vừa nhận bản mới. onStorage: `storage` vừa đổi. */
export async function setupOffline(handlers) {
  events = handlers;
  window.addEventListener('beforeinstallprompt', event => {
    event.preventDefault();
    installPrompt = event;
    events.onInstallable();
  });
  window.addEventListener('appinstalled', () => { installPrompt = null; events.onInstallable(); });
  if (isEmbedded || !('serviceWorker' in navigator)) return;
  const isFirstVisit = !navigator.serviceWorker.controller;
  // Chế độ tiết kiệm dữ liệu: chỉ tải khi người dùng bấm "Lưu ngay"
  const start = () => { if (navigator.connection?.saveData) setStorage({ state: 'paused' }); else download().catch(() => {}); };
  navigator.serviceWorker.addEventListener('controllerchange', () => { if (!isFirstVisit) events.onUpdated(); start(); });
  navigator.storage?.persist?.();
  try {
    // 'none': luôn hỏi lại máy chủ về precache.js, nếu không bản sửa mới sẽ tới chậm
    const registration = await navigator.serviceWorker.register('sw.js', { updateViaCache: 'none' });
    document.addEventListener('visibilitychange', () => { if (!document.hidden) registration.update().catch(() => {}); });
    window.addEventListener('online', start);
    if (!isFirstVisit) start();
  } catch { /* không có offline thì app vẫn chạy khi có mạng */ }
}
