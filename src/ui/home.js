import { EQUIPMENT, filterMoves, LEVELS, loadCatalog, nameOf } from '../core/catalog.js';
import { loadMuscles, picture } from '../core/data.js';
import { canInstall, download, install, storage } from '../core/offline.js';
import { prefs, setPref } from '../core/prefs.js';
import { ISSUES, profile } from '../core/profile.js';
import { esc } from './html.js';
import { icons } from './icons.js';
import { nav } from './nav.js';

const NO_FILTER = { equipment: [], muscle: '', level: 0 };
let filter = { ...NO_FILTER }; // giữ khi mở một bài rồi quay lại
let scroll = 0;

const option = (value, name, current) => `<option value="${value}"${value === current ? ' selected' : ''}>${esc(name)}</option>`;

function card(move) {
  const role = filter.muscle && move.muscles ? (move.muscles.main.includes(filter.muscle) ? 'cơ chính' : 'cơ phụ') : '';
  const caption = move.equipment ? [nameOf(EQUIPMENT, move.equipment), nameOf(LEVELS, move.level).toLowerCase(), role].filter(Boolean).join(', ') : move.caption;
  const issues = ISSUES.filter(issue => profile.issues.includes(issue.id) && move.avoid?.includes(issue.id)).map(issue => issue.name.toLowerCase());
  return `<a class="card" href="#${move.id}"><img src="${picture.cover(move.id)}" alt="" width="480" height="560" loading="lazy">
    <span class="card-name">${esc(move.name)}</span><span class="card-group">${esc(caption)}</span>${issues.length ? `<span class="card-warn">Cẩn thận: ${issues.join(', ')}</span>` : ''}</a>`;
}

const filters = muscles => `<div class="filters">
  <div class="chips" role="group" aria-label="Dụng cụ">${EQUIPMENT.map(item => `<button type="button" data-equipment="${item.id}" aria-pressed="${filter.equipment.includes(item.id)}">${item.name}</button>`).join('')}</div>
  <label class="field">Nhóm cơ<select name="muscle">${option('', 'Tất cả', filter.muscle)}${muscles.map(group => option(group.id, group.name, filter.muscle)).join('')}</select></label>
  <label class="field">Mức<select name="level">${option(0, 'Tất cả', filter.level)}${LEVELS.map(level => option(level.id, level.name, filter.level)).join('')}</select></label></div>`;

function results(moves) {
  const shown = filterMoves(moves, filter), isFiltered = filter.equipment.length || filter.muscle || filter.level;
  const count = isFiltered ? `<p class="count" role="status"><span>${shown.length ? `Có ${shown.length} bài` : 'Không có bài nào khớp'}</span><button type="button" class="clear">Bỏ lọc</button></p>` : '';
  return `${count}<div class="cards">${shown.map(card).join('')}</div>`;
}

function storageText() {
  if (storage.state === 'saving') return `Đang lưu để dùng khi mất mạng: ${Math.floor(100 * (1 - storage.missing / storage.total))}%`;
  if (storage.state === 'done') return 'Đã lưu đủ, dùng được khi mất mạng.';
  if (storage.state === 'paused') return 'Chưa lưu đủ để dùng khi mất mạng. <button type="button" class="save">Lưu ngay</button>';
  return '';
}

export async function homePage() {
  const [{ sections }, { groups }] = await Promise.all([loadCatalog(), loadMuscles()]);
  let section = sections.find(item => item.id === prefs.section) ?? sections[0];
  const hasFilters = () => section.moves.some(move => move.equipment);
  const tab = item => `<button type="button" data-section="${item.id}" aria-pressed="${item === section}"><b>${esc(item.name)}</b><span>${item.moves.length} ${item.moves.some(move => move.equipment) ? 'bài' : 'thức'}</span></button>`;
  const chainLink = () => (section.chain ? `<a class="chain" href="#${section.moves[0].id}/lien">${icons.play}<span>Chạy liền cả bài</span><small>${Math.round(section.seconds / 60)} phút</small></a>` : '');
  const body = () => `<h2>${esc(section.name)}</h2><p>${esc(section.note)}</p>${chainLink()}${hasFilters() ? filters(groups) : ''}<div class="results">${results(section.moves)}</div>`;
  return {
    title: 'Tập Đúng',
    html: `<div class="home"><header class="home-head"><h1>Tập Đúng</h1><button class="install" type="button" hidden>Cài lên điện thoại</button></header>
      <div class="sections" role="group" aria-label="Chọn phần tập">${sections.map(tab).join('')}</div>
      <section class="group">${body()}</section>
      <footer><p class="storage"></p><a href="#nguon">Nguồn và giấy phép</a></footer></div>${nav('moves')}`,
    ready(root) {
      const find = selector => root.querySelector(selector);
      const button = find('.install');
      const refresh = () => { button.hidden = !canInstall(); find('.storage').innerHTML = storageText(); };
      const showResults = () => { find('.results').innerHTML = results(section.moves); };
      button.onclick = async () => { await install(); refresh(); };

      root.addEventListener('click', event => {
        const target = event.target.closest('button');
        if (target?.dataset.section) {
          section = sections.find(item => item.id === target.dataset.section);
          setPref('section', section.id);
          for (const item of root.querySelectorAll('[data-section]')) item.setAttribute('aria-pressed', item === target);
          if (hasFilters()) filter = { ...NO_FILTER };
          find('.group').innerHTML = body();
        } else if (target?.dataset.equipment) {
          const id = target.dataset.equipment, on = !filter.equipment.includes(id);
          filter.equipment = on ? [...filter.equipment, id] : filter.equipment.filter(item => item !== id);
          target.setAttribute('aria-pressed', on);
          showResults();
        } else if (target?.matches('.clear')) {
          filter = { ...NO_FILTER };
          find('.group').innerHTML = body();
        } else if (target?.matches('.save')) download();
      });
      root.addEventListener('change', event => {
        const { name, value } = event.target;
        if (name === 'muscle') filter.muscle = value;
        if (name === 'level') filter.level = Number(value);
        showResults();
      });
      refresh();
      scrollTo(0, scroll);
      return { refresh, leave() { scroll = scrollY; } };
    },
  };
}
