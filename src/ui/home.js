import { loadCatalog } from '../core/catalog.js';
import { loadMuscles } from '../core/data.js';
import { canInstall, download, install, storage } from '../core/offline.js';
import { prefs, setPref } from '../core/prefs.js';
import { cardBody, createBrowser, noFilter } from './browser.js';
import { loadPlans, wholeFormId } from '../core/plans.js';
import { icons } from './icons.js';
import { nav } from './nav.js';
import { todayCard, watchDay } from './schedule.js';

const state = { section: prefs.section, filter: noFilter() }; // giữ khi mở một bài rồi quay lại
let scroll = 0;

const card = (move, muscle) => `<a class="card" href="#${move.id}">${cardBody(move, muscle)}</a>`;
const chainLink = section => (section.chain ? `<a class="chain" href="#${section.moves[0].id}/lien">${icons.play}<span>Chạy liền cả bài</span><small>${Math.round(section.seconds / 60)} phút</small></a><a class="chain plain" href="#tap/${wholeFormId(section)}">${icons.check}<span>Tập và ghi nhật ký</span></a>` : '');

function storageText() {
  if (storage.state === 'saving') return `Đang lưu để dùng khi mất mạng: ${Math.floor(100 * (1 - storage.missing / storage.total))}%`;
  if (storage.state === 'done') return 'Đã lưu đủ, dùng được khi mất mạng.';
  if (storage.state === 'paused') return 'Chưa lưu đủ để dùng khi mất mạng. <button type="button" class="save">Lưu ngay</button>';
  return '';
}

export async function homePage() {
  const [{ sections }, { groups }, plans] = await Promise.all([loadCatalog(), loadMuscles(), loadPlans()]);
  const browser = createBrowser({ sections, groups, state, card, intro: chainLink, onSection: id => setPref('section', id) });
  return {
    title: 'Tập Đúng',
    html: `<div class="home"><header class="home-head"><h1>Tập Đúng</h1><button class="install" type="button" hidden>Cài lên điện thoại</button></header>
      <div class="today-box">${todayCard(plans)}</div>
      <a class="chain plain" href="#ky-nang">${icons.stairs}<span>Lộ trình kỹ năng khó</span></a>
      ${browser.html()}
      <footer><p class="storage"></p><a href="#nguon">Nguồn và giấy phép</a></footer></div>${nav('moves')}`,
    ready(root) {
      const find = selector => root.querySelector(selector);
      const button = find('.install');
      const refresh = () => { button.hidden = !canInstall(); find('.storage').innerHTML = storageText(); };
      button.onclick = async () => { await install(); refresh(); };
      browser.start(root);
      root.addEventListener('click', event => { if (event.target.closest('.save')) download(); });
      refresh();
      scrollTo(0, scroll);
      const watch = watchDay(() => { find('.today-box').innerHTML = todayCard(plans); });
      return { refresh, leave() { scroll = scrollY; watch.leave(); } };
    },
  };
}
