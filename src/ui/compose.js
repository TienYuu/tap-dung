import { indexMoves, loadCatalog } from '../core/catalog.js';
import { loadMuscles, picture } from '../core/data.js';
import { worriesOf } from '../core/profile.js';
import { clamp, createWorkout, findWorkout, itemFor, LIMITS, removeWorkout, saveWorkout, titleOf, unitOf, withKnownMoves, workouts } from '../core/workouts.js';
import { cardBody, createBrowser, noFilter } from './browser.js';
import { esc } from './html.js';
import { icons } from './icons.js';
import { summary } from './workouts.js';
import { bindWrap, wrapView } from './wrap.js';

const DEFAULTS = { reps: 10, time: 30 };
const EDGE = 90, SCROLL_STEP = 14; // px, kéo gần mép màn hình thì trang tự cuộn
const picker = { section: 'calisthenics', filter: noFilter() };

const number = (field, label, value, limits = LIMITS[field]) => `<label class="field">${label}<input type="number" inputmode="numeric" data-field="${field}" min="${limits[0]}" max="${limits[1]}" value="${value}"></label>`;

function itemRow(item, place, moves) {
  const move = moves.get(item.move), worries = worriesOf(move);
  return `<li class="item" data-place="${place}">
    <img src="${picture.cover(item.move)}" alt="" width="480" height="560">
    <div class="item-name"><b>${esc(move.name)}</b>${worries.length ? `<span class="card-warn">Cẩn thận: ${worries.join(', ')}</span>` : ''}</div>
    <button type="button" class="grip" aria-label="Đổi chỗ ${esc(move.name)}: kéo, hoặc bấm phím mũi tên lên xuống">${icons.grip}</button>
    <button type="button" class="drop" aria-label="Bỏ ${esc(move.name)}">${icons.close}</button>
    <div class="numbers">${number('sets', 'Số hiệp', item.sets)}${number('amount', 'Mỗi hiệp', item.amount, LIMITS[item.kind])}
      <label class="field"><span>Tính theo</span><select data-field="kind">${['reps', 'time'].map(kind => `<option value="${kind}"${kind === item.kind ? ' selected' : ''}>${unitOf(move, kind)}</option>`).join('')}</select></label>
      ${number('rest', 'Nghỉ (giây)', item.rest)}</div>
    ${place ? `<label class="join"><input type="checkbox" name="join"${item.join ? ' checked' : ''}>Tập xen kẽ với động tác trên, mỗi lượt một hiệp</label>` : ''}
    <p class="hint">Gợi ý: ${esc(move.dose)}</p></li>`;
}

/** Trang soạn một bài. id là "moi" thì tạo bài mới. Mọi thay đổi được lưu ngay. */
export async function composePage(id) {
  const [catalog, { groups }] = await Promise.all([loadCatalog(), loadMuscles()]);
  const moves = indexMoves(catalog), found = findWorkout(id);
  if (!found && id !== 'moi') return { title: 'Bài của tôi', html: '<div class="about"><h1>Không tìm thấy bài tập này</h1><p><a href="#bai-tap">Về bài của tôi</a></p></div>' };
  const workout = found ? withKnownMoves(found, moves) : { ...createWorkout(), name: `Bài tập ${workouts.length + 1}` };
  const card = (move, muscle) => `<button type="button" class="card" data-pick="${move.id}" aria-pressed="${workout.items.some(item => item.move === move.id)}">${cardBody(move, muscle)}<i>${icons.check}</i></button>`;
  const browser = createBrowser({ sections: catalog.sections, groups, state: picker, card, search: true });
  return {
    title: found ? titleOf(workout) : 'Soạn bài mới',
    html: `<div class="compose"><header class="compose-head"><a class="back" href="#bai-tap" aria-label="Về bài của tôi">${icons.back}</a><h1>${found ? 'Sửa bài tập' : 'Soạn bài mới'}</h1></header>
      <label class="field">Tên bài<input type="text" name="name" maxlength="60" value="${esc(workout.name)}" autocomplete="off"></label>
      <p class="sum" role="status"></p>
      <ol class="items"></ol>
      <button type="button" class="add">${icons.plus}<span>Thêm động tác</span></button>
      <div class="rounds"><div class="numbers">${number('rounds', 'Lặp cả bài (vòng)', workout.rounds)}${number('roundRest', 'Nghỉ giữa các vòng (giây)', workout.roundRest)}</div></div>
      <section class="wrap"></section>
      <p class="save-note" role="status"></p>
      <div class="compose-end"><a class="chain" href="#tap/${workout.id}">${icons.play}<span>Tập bài này</span></a><button type="button" class="delete">Xoá bài tập</button></div>
      <dialog class="picker" aria-label="Thêm động tác"><header><h2>Thêm động tác</h2><button type="button" class="done"></button></header><div class="picker-body">${browser.html()}</div></dialog></div>`,
    ready(root) {
      browser.start(root.querySelector('.picker'));
      return start(root, workout, moves);
    },
  };
}

function start(root, workout, moves) {
  const find = selector => root.querySelector(selector);
  const list = find('.items'), dialog = find('.picker');

  const showWrap = () => { find('.wrap').innerHTML = wrapView(workout, moves); };

  function showSummary() {
    const { items, rounds } = workout;
    find('.sum').textContent = items.length ? summary(workout, moves) : 'Bấm Thêm động tác để bắt đầu.';
    find('.rounds').hidden = find('.compose-end .chain').hidden = !items.length;
    find('[data-field=roundRest]').closest('.field').hidden = rounds < 2;
    showWrap();
    find('.done').textContent = items.length ? `Xong (${items.length})` : 'Đóng';
  }

  /** Bài không còn động tác nào thì không giữ. */
  function save() {
    const saved = workout.items.length ? saveWorkout(workout) : removeWorkout(workout.id);
    find('.save-note').textContent = saved ? '' : 'Máy không cho lưu. Hãy tắt chế độ ẩn danh rồi soạn lại.';
    if (workout.items.length) history.replaceState(null, '', `#bai-tap/${workout.id}`);
    showSummary();
  }

  function showItems() {
    list.innerHTML = workout.items.map((item, place) => itemRow(item, place, moves)).join('');
  }

  function shift(from, to) {
    workout.items.splice(to, 0, ...workout.items.splice(from, 1));
    save();
    showItems();
  }

  /** Kéo để đổi chỗ. Các hàng khác nhường chỗ quanh hàng đang kéo, vì dời chính nó thì trình duyệt nhả con trỏ ra. */
  function drag(event, grip) {
    const row = grip.closest('.item'), from = Number(row.dataset.place);
    let grab = event.clientY - row.getBoundingClientRect().top, at = event.clientY, frame = 0;
    grip.setPointerCapture(event.pointerId);
    row.classList.add('dragging');
    const follow = () => {
      frame = requestAnimationFrame(follow);
      if (at < EDGE) scrollBy(0, -SCROLL_STEP); else if (at > innerHeight - EDGE) scrollBy(0, SCROLL_STEP);
      row.style.transform = '';
      const middle = at - grab + row.offsetHeight / 2, before = row.previousElementSibling, after = row.nextElementSibling;
      const middleOf = other => { const box = other.getBoundingClientRect(); return box.top + box.height / 2; };
      if (before && middle < middleOf(before)) row.after(before);
      else if (after && middle > middleOf(after)) row.before(after);
      row.style.transform = `translateY(${at - grab - row.getBoundingClientRect().top}px)`;
    };
    const move = next => { at = next.clientY; };
    const end = () => {
      cancelAnimationFrame(frame);
      grip.removeEventListener('pointermove', move);
      row.classList.remove('dragging');
      row.style.transform = '';
      const to = [...list.children].indexOf(row);
      if (to !== from) shift(from, to);
    };
    grip.addEventListener('pointermove', move);
    grip.addEventListener('lostpointercapture', end, { once: true });
    follow();
  }

  list.addEventListener('pointerdown', event => {
    const grip = event.target.closest('.grip');
    if (grip && event.button === 0) drag(event, grip);
  });
  list.addEventListener('keydown', event => {
    const grip = event.target.closest('.grip'), by = { ArrowUp: -1, ArrowDown: 1 }[event.key];
    if (!grip || !by) return;
    event.preventDefault();
    const from = Number(grip.closest('.item').dataset.place), to = from + by;
    if (to < 0 || to >= workout.items.length) return;
    shift(from, to);
    list.children[to].querySelector('.grip').focus();
  });

  root.addEventListener('change', ({ target }) => {
    const { field } = target.dataset, item = workout.items[target.closest('.item')?.dataset.place];
    if (target.name === 'name') workout.name = target.value.trim();
    else if (target.name === 'join') { if (target.checked) item.join = true; else delete item.join; }
    else if (field === 'kind') {
      const { plan } = moves.get(item.move);
      item.kind = target.value;
      item.amount = plan.kind === item.kind ? plan.amount : DEFAULTS[item.kind];
      showItems();
    } else if (field) {
      const owner = item ?? workout;
      target.value = owner[field] = clamp(target.value, field === 'amount' ? item.kind : field, owner[field]);
    } else return;
    save();
  });

  root.addEventListener('click', event => {
    const button = event.target.closest('button');
    if (!button) return;
    if (button.matches('.add')) {
      // đánh dấu lại, vì có thể vừa bỏ bớt động tác ở ngoài
      for (const card of dialog.querySelectorAll('[data-pick]')) card.setAttribute('aria-pressed', workout.items.some(item => item.move === card.dataset.pick));
      dialog.showModal();
    } else if (button.matches('.done')) dialog.close();
    else if (button.matches('.drop')) {
      workout.items.splice(button.closest('.item').dataset.place, 1);
      save();
      showItems();
    } else if (button.dataset.pick) {
      const { pick } = button.dataset, isIn = workout.items.some(item => item.move === pick);
      workout.items = isIn ? workout.items.filter(item => item.move !== pick) : [...workout.items, itemFor(moves.get(pick))];
      button.setAttribute('aria-pressed', !isIn);
      save();
    } else if (button.matches('.delete')) {
      if (!button.classList.contains('sure')) {
        button.classList.add('sure');
        button.textContent = 'Bấm lần nữa để xoá';
        return;
      }
      removeWorkout(workout.id);
      location.replace('#bai-tap');
    }
  });

  dialog.addEventListener('close', showItems); // cả khi đóng bằng nút quay lại của điện thoại

  bindWrap(find('.wrap'), showWrap);
  showItems();
  showSummary();
}
