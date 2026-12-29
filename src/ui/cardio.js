import { addCardio, cardio, GOAL, MINUTES, removeCardio, TYPES, weekMinutes } from '../core/cardio.js';
import { nameOf } from '../core/catalog.js';
import { dayMonth, isDate, today } from '../core/dates.js';
import { icons } from './icons.js';

const WHO = 'https://www.who.int/europe/news-room/fact-sheets/item/physical-activity';
const NOT_SAVED = 'Máy không cho lưu. Hãy tắt chế độ ẩn danh rồi thử lại.';

function statusText({ total, hard }) {
  if (!total) return 'Chưa ghi lần nào trong 7 ngày qua.';
  const counted = hard ? ' (phút nặng tính gấp đôi)' : '';
  return total >= GOAL ? `Đã đủ ${GOAL} phút${counted}.` : `Còn ${GOAL - total} phút nữa là đủ ${GOAL}${counted}.`;
}

/** Số phút 7 ngày so với mức của WHO. */
function meter() {
  const week = weekMinutes(cardio);
  return `<p class="figure"><b>${week.total}</b> phút trong 7 ngày</p>
    <i class="volume-bar" aria-hidden="true"><i style="width:${Math.min(100, week.total / GOAL * 100)}%"></i></i><p class="sum">${statusText(week)}</p>`;
}

/** Phần đi bộ, chạy, đạp xe ở trang Nhật ký: số phút tuần này và ô ghi thêm. */
export const cardioView = () => `<section class="cardio"><h2>Đi bộ, chạy, đạp xe</h2><div class="cardio-week" role="status">${meter()}</div>
  <details><summary>Ghi thêm một lần</summary><form class="fields">
    <label class="field">Hoạt động<select name="type">${TYPES.map(({ id, name }) => `<option value="${id}">${name}</option>`).join('')}</select></label>
    <label class="field">Số phút<input type="number" name="minutes" inputmode="numeric" min="${MINUTES[0]}" max="${MINUTES[1]}" value="30" required></label>
    <fieldset class="field wide"><legend>Mức sức</legend><div class="checks"><label><input type="radio" name="effort" value="moderate" checked><span>Vừa, vẫn nói chuyện được</span></label><label><input type="radio" name="effort" value="hard"><span>Nặng, chỉ nói được vài từ</span></label></div></fieldset>
    <label class="field">Ngày<input type="date" name="date" max="${today()}" value="${today()}" required></label>
    <button type="submit" class="done">Ghi lại</button></form><p class="fine"><a href="${WHO}" target="_blank" rel="noopener">WHO khuyên (tiếng Anh)</a> người lớn mỗi tuần vận động vừa sức ít nhất 150 phút, hoặc nặng 75 phút, cùng với tập sức mạnh từ 2 ngày. Buổi tập trong app không cộng vào số phút này.</p></details>
  <p class="cardio-note" role="status"></p></section>`;

export const cardioRow = ({ id, date, type, minutes, hard }) => `<li><div><b>${dayMonth(date)}</b><span><strong>${nameOf(TYPES, type)}</strong>${minutes} phút, ${hard ? 'nặng' : 'vừa sức'}</span><button type="button" data-remove-cardio="${id}" aria-label="Xoá ${nameOf(TYPES, type).toLowerCase()} ngày ${dayMonth(date)}">${icons.close}</button></div></li>`;

/** onChange(ngày vừa ghi, hoặc undefined khi xoá) chạy sau mỗi lần đổi, để trang vẽ lại lịch và danh sách. */
export function bindCardio(root, onChange) {
  const box = root.querySelector('.cardio'), form = box.querySelector('form'), note = box.querySelector('.cardio-note');
  const show = (saved, text, date) => {
    note.textContent = saved ? text : NOT_SAVED;
    box.querySelector('.cardio-week').innerHTML = meter();
    onChange(date);
  };
  form.elements.type.addEventListener('change', ({ target }) => { form.elements.effort.value = TYPES.find(({ id }) => id === target.value).hard ? 'hard' : 'moderate'; });
  form.addEventListener('submit', event => {
    event.preventDefault();
    const { type, minutes, effort, date } = form.elements;
    if (!isDate(date.value) || date.value > today()) return;
    const saved = addCardio({ type: type.value, minutes: Number(minutes.value), hard: effort.value === 'hard', date: date.value });
    show(saved, `Đã ghi ${minutes.value} phút ${nameOf(TYPES, type.value).toLowerCase()}, ngày ${dayMonth(date.value)}.`, date.value);
    if (saved) box.querySelector('details').open = false;
  });
  root.addEventListener('click', event => {
    const id = event.target.closest('[data-remove-cardio]')?.dataset.removeCardio;
    if (id) show(removeCardio(id), 'Đã xoá.');
  });
}
