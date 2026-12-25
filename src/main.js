import { setupOffline } from './core/offline.js';
import { aboutPage } from './ui/about.js';
import { healthPage } from './ui/health.js';
import { homePage } from './ui/home.js';
import { movePage } from './ui/move.js';

const app = document.getElementById('app');
const toast = document.getElementById('toast');
let page = null;
let visit = 0;
let stage = null;
let toastTimer = 0;

/** Phần 3D nặng nên chỉ nạp khi mở động tác đầu tiên. */
async function openMove(id, chained) {
  const [content, module] = await Promise.all([movePage(id, () => stage, chained), import('./stage/stage.js').catch(() => null)]);
  if (!stage && module) try { stage = new module.Stage(); } catch (error) { console.error(error); }
  return content;
}

function route() {
  const name = decodeURIComponent(location.hash.slice(1));
  if (!name) return homePage();
  if (name === 'nguon') return aboutPage();
  if (name === 'suc-khoe') return healthPage();
  const [id, mode] = name.split('/'); // "giuong-cung/lien": đang chạy liền cả bài
  return openMove(id, mode === 'lien');
}

async function show() {
  const mine = ++visit;
  let content;
  try { content = await route(); } catch (error) {
    console.error(error);
    content = { title: 'Tập Đúng', html: '<div class="about"><h1>Không mở được trang này</h1><p>Kiểm tra mạng rồi thử lại, hoặc <a href="#">về danh sách</a>.</p></div>' };
  }
  if (mine !== visit) return;
  page?.leave?.();
  document.title = content.title === 'Tập Đúng' ? content.title : `${content.title} · Tập Đúng`;
  app.innerHTML = '';
  const root = document.createElement('div');
  root.innerHTML = content.html;
  app.append(root);
  scrollTo(0, 0);
  page = content.ready?.(root) ?? null;
}

function say(text) {
  toast.textContent = text;
  toast.hidden = false;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => { toast.hidden = true; }, 5000);
}

addEventListener('hashchange', show);
setupOffline({
  onSaved: () => say('Đã lưu xong. Từ giờ app chạy được khi mất mạng.'),
  onUpdated: () => say('Đã có bản mới. Đóng app rồi mở lại để dùng.'),
  onInstallable: () => page?.refresh?.(),
  onStorage: () => page?.refresh?.(),
});
show();
