import { EQUIPMENT, filterMoves, LEVELS, nameOf } from '../core/catalog.js';
import { worriesOf } from '../core/profile.js';
import { picture } from '../core/data.js';
import { esc } from './html.js';

export const noFilter = () => ({ equipment: [], muscle: '', level: 0, text: '' });
const option = (value, name, current) => `<option value="${value}"${value === current ? ' selected' : ''}>${esc(name)}</option>`;

/** Phần trong của một thẻ động tác: ảnh, tên, dụng cụ, lời nhắc. muscle: nhóm cơ đang lọc. */
export function cardBody(move, muscle = '') {
  const role = muscle && move.muscles ? (move.muscles.main.includes(muscle) ? 'cơ chính' : 'cơ phụ') : '';
  const caption = move.equipment ? [nameOf(EQUIPMENT, move.equipment), nameOf(LEVELS, move.level).toLowerCase(), role].filter(Boolean).join(', ') : move.caption;
  const worries = worriesOf(move);
  return `<img src="${picture.cover(move.id)}" alt="" width="480" height="560" loading="lazy">
    <span class="card-name">${esc(move.name)}</span><span class="card-group">${esc(caption)}</span>${worries.length ? `<span class="card-warn">Cẩn thận: ${worries.join(', ')}</span>` : ''}`;
}

/**
 * Danh sách động tác chia phần, có bộ lọc. Dùng ở trang đầu và lúc soạn bài.
 * state: { section, filter }, người gọi giữ để lần sau mở lại đúng chỗ. card(move, muscle): HTML của một thẻ.
 * intro(section): phần thêm dưới tên mục. search: có ô tìm theo tên trong mọi phần.
 */
export function createBrowser({ sections, groups, state, card, intro = () => '', search = false, onSection = () => {} }) {
  const section = () => sections.find(item => item.id === state.section) ?? sections[0];
  const hasFilters = () => section().moves.some(move => move.equipment);

  const countOf = item => item.count ?? `${item.moves.length} ${item.moves.some(move => move.equipment) ? 'bài' : 'thức'}`;
  const tab = item => `<button type="button" data-section="${item.id}" aria-pressed="${item === section()}"><b>${esc(item.name)}</b><span>${esc([item.kind, countOf(item)].filter(Boolean).join(', '))}</span></button>`;
  /** Dụng cụ có trong mục. Chỉ có một loại thì không cần hàng nút lọc. */
  const kinds = () => EQUIPMENT.filter(({ id }) => section().moves.some(move => move.equipment === id));
  const filters = () => `<div class="filters">
    ${kinds().length < 2 ? '' : `<div class="chips" role="group" aria-label="Dụng cụ">${kinds().map(item => `<button type="button" data-equipment="${item.id}" aria-pressed="${state.filter.equipment.includes(item.id)}">${item.name}</button>`).join('')}</div>`}
    <label class="field">Nhóm cơ<select name="muscle">${option('', 'Tất cả', state.filter.muscle)}${groups.map(group => option(group.id, group.name, state.filter.muscle)).join('')}</select></label>
    <label class="field">Mức<select name="level">${option(0, 'Tất cả', state.filter.level)}${LEVELS.map(level => option(level.id, level.name, state.filter.level)).join('')}</select></label></div>`;

  function results() {
    const { filter } = state, isFiltered = filter.equipment.length || filter.muscle || filter.level || filter.text;
    const shown = filterMoves(filter.text ? sections.flatMap(item => item.moves) : section().moves, filter);
    const count = isFiltered ? `<p class="count" role="status"><span>${shown.length ? `Có ${shown.length} bài` : 'Không có bài nào khớp'}</span><button type="button" class="clear">Bỏ lọc</button></p>` : '';
    return `${count}<div class="cards">${shown.map(move => card(move, filter.muscle)).join('')}</div>`;
  }

  const group = () => `<h2>${esc(section().name)}</h2><p>${esc(section().note)}</p>${intro(section())}${hasFilters() ? filters() : ''}`;
  const html = () => `<div class="browser">
    ${search ? `<label class="field search">Tìm theo tên<input type="search" name="text" value="${esc(state.filter.text)}" autocomplete="off" placeholder="Ví dụ: chống đẩy"></label>` : ''}
    <div class="browser-sections"${state.filter.text ? ' hidden' : ''}><div class="sections" role="group" aria-label="Chọn phần tập">${sections.map(tab).join('')}</div><section class="group">${group()}</section></div>
    <div class="results">${results()}</div></div>`;

  function start(root) {
    const find = selector => root.querySelector(selector);
    const showResults = () => {
      find('.browser-sections').hidden = Boolean(state.filter.text);
      find('.results').innerHTML = results();
    };
    const showAll = () => {
      find('.group').innerHTML = group();
      showResults();
    };
    root.addEventListener('click', event => {
      const target = event.target.closest('button');
      if (target?.dataset.section) {
        state.filter = noFilter();
        state.section = target.dataset.section;
        onSection(state.section);
        for (const item of root.querySelectorAll('[data-section]')) item.setAttribute('aria-pressed', item === target);
        showAll();
      } else if (target?.dataset.equipment) {
        const id = target.dataset.equipment, { equipment } = state.filter, on = !equipment.includes(id);
        state.filter.equipment = on ? [...equipment, id] : equipment.filter(item => item !== id);
        target.setAttribute('aria-pressed', on);
        showResults();
      } else if (target?.matches('.clear')) {
        state.filter = noFilter();
        if (search) find('[name=text]').value = '';
        showAll();
      }
    });
    root.addEventListener('change', ({ target: { name, value } }) => {
      if (name === 'muscle') state.filter.muscle = value;
      else if (name === 'level') state.filter.level = Number(value);
      else return;
      showResults();
    });
    root.addEventListener('input', ({ target }) => {
      if (target.name !== 'text') return;
      state.filter = { ...noFilter(), text: target.value.trim() };
      find('.group').innerHTML = group();
      showResults();
    });
  }

  return { html, start };
}
