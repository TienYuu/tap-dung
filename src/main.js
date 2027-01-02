import { setupOffline } from './core/offline.js';
import { aboutPage } from './ui/about.js';
import { composePage } from './ui/compose.js';
import { foodPage } from './ui/food.js';
import { healthPage } from './ui/health.js';
import { homePage } from './ui/home.js';
import { journalPage } from './ui/journal.js';
import { movePage } from './ui/move.js';
import { progressPage } from './ui/progress.js';
import { recordPage } from './ui/record.js';
import { samplesPage } from './ui/samples.js';
import { schedulePage } from './ui/schedule.js';
import { skillsPage } from './ui/skills.js';
import { trainPage } from './ui/train.js';
import { workoutsPage } from './ui/workouts.js';

const app = document.getElementById('app');
const toast = document.getElementById('toast');
let page = null;
let visit = 0;
let stage = null;
let toastTimer = 0;

/** Phần 3D nặng nên chỉ nạp khi mở trang đầu tiên cần tới nó. */
async function withStage(task) {
  const [content, module] = await Promise.all([task, import('./stage/stage.js').catch(() => null)]);
  if (!stage && module) try { stage = new module.Stage(); } catch (error) { console.error(error); }
  return content;
}

function route() {
  const name = decodeURIComponent(location.hash.slice(1));
  if (!name) return homePage();
  if (name === 'nguon') return aboutPage();
  if (name === 'suc-khoe') return healthPage();
  const [first, second] = name.split('/');
  if (first === 'bai-tap') return second ? composePage(second) : workoutsPage();
  if (first === 'bai-mau') return samplesPage(second);
  if (first === 'calo') return foodPage(second);
  if (first === 'ky-nang') return skillsPage(second);
  if (first === 'lich') return schedulePage(second);
  if (first === 'nhat-ky') return second ? recordPage(second) : journalPage();
  if (first === 'tien-bo') return progressPage(second);
  if (first === 'tap') return withStage(trainPage(second, () => stage));
  return withStage(movePage(first, () => stage, second === 'lien')); // "giuong-cung/lien": đang chạy liền cả bài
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
