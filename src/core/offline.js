/** Trang nằm trong khung của trang khác (bản xem thử). Ở đó không cài app được. */
const isEmbedded = (() => {
  try { return window.self !== window.top; } catch { return true; }
})();

let installPrompt = null;
export const canInstall = () => Boolean(installPrompt);
export async function install() {
  const prompt = installPrompt;
  installPrompt = null;
  await prompt?.prompt();
}

/** onReady: đã lưu xong để dùng khi mất mạng. onUpdated: vừa nhận bản mới. */
export async function setupOffline({ onReady, onUpdated, onInstallable }) {
  window.addEventListener('beforeinstallprompt', event => {
    event.preventDefault();
    installPrompt = event;
    onInstallable();
  });
  window.addEventListener('appinstalled', () => { installPrompt = null; onInstallable(); });
  if (isEmbedded || !('serviceWorker' in navigator)) return;
  const isFirstVisit = !navigator.serviceWorker.controller;
  navigator.serviceWorker.addEventListener('controllerchange', () => { if (!isFirstVisit) onUpdated(); });
  navigator.storage?.persist?.();
  try {
    // 'none': luôn hỏi lại máy chủ về precache.js, nếu không bản sửa mới sẽ tới chậm
    const registration = await navigator.serviceWorker.register('sw.js', { updateViaCache: 'none' });
    document.addEventListener('visibilitychange', () => { if (!document.hidden) registration.update().catch(() => {}); });
    await navigator.serviceWorker.ready;
    if (isFirstVisit) onReady();
  } catch { /* không có offline thì app vẫn chạy khi có mạng */ }
}
