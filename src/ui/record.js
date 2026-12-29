import { picture } from '../core/data.js';
import { dateOf, DAY_NAMES, dayMonth, weekdayOf } from '../core/dates.js';
import { doneSets, findRecord, journal, removeRecord, saveRecord } from '../core/journal.js';
import { loadPlans } from '../core/plans.js';
import { worriesOf } from '../core/profile.js';
import { adviceFor, historyOf, newRecords } from '../core/progress.js';
import { dropSession } from '../core/session.js';
import { isForm, titleOf } from '../core/workouts.js';
import { setsText, setText } from './format.js';
import { esc } from './html.js';
import { icons } from './icons.js';
import { adviceText } from './progress.js';
import { asksSpare, bindSetEditors, setEditor, spareSelect } from './stepper.js';

const NOT_SAVED = 'Máy không cho lưu nhật ký. Hãy tắt chế độ ẩn danh, hoặc xoá bớt dữ liệu của trình duyệt.';

export const recordTime = record => `${Math.max(1, Math.round(record.seconds / 60))} phút, ${doneSets(record)} trên ${record.total} hiệp`;

/** Từng động tác trong buổi. Thức dưỡng sinh chỉ ghi số lượt, bài khác sửa được từng hiệp. */
function entryRow({ move: id, kind, sets }, place, moves) {
  const move = moves.get(id);
  if (!move) return '';
  const head = `<img src="${picture.cover(id)}" alt="" width="480" height="560" loading="lazy">`;
  if (isForm(move)) return `<li class="entry">${head}<div><b>${esc(move.name)}</b><p>${setsText(sets, kind, move)}</p></div></li>`;
  return `<li class="entry">${head}<div><b><a href="#tien-bo/${id}">${esc(move.name)}</a></b></div>
    <ol>${sets.map((set, i) => `<li data-set="${place}-${i}"><span>${i + 1}</span>${setEditor(set, kind, move, `hiệp ${i + 1} ${esc(move.name)}`)}${asksSpare(move, kind) ? spareSelect(set.spare, `hiệp ${i + 1} ${esc(move.name)}`) : ''}</li>`).join('')}</ol></li>`;
}

function newsText(record, moves) {
  const news = newRecords(record, journal).filter(({ move }) => moves.has(move) && !isForm(moves.get(move)));
  return news.length ? `<div class="news"><h2>Kỷ lục mới</h2><ul>${news.map(({ move, kind, set }) => `<li><b>${esc(moves.get(move).name)}</b> ${setText(set, kind, moves.get(move))}</li>`).join('')}</ul></div>` : '';
}

function nextText(record, moves) {
  const rows = [...new Set(record.entries.map(({ move }) => move))].map(id => moves.get(id)).filter(move => move && !isForm(move)).map(move => {
    const advice = adviceFor(move, historyOf(move.id, journal), worriesOf(move).length > 0);
    return advice && `<dt><a href="#tien-bo/${move.id}">${esc(move.name)}</a></dt><dd>${adviceText(advice, move, moves)}</dd>`;
  }).filter(Boolean);
  return rows.length ? `<h2>Buổi tới</h2><dl class="levels">${rows.join('')}</dl>` : '';
}

/** Phần sửa số đã làm, dùng ở trang tập xong và trang một buổi trong nhật ký. isLatest: có gợi ý cho buổi tới. */
export function recordEditor(record, moves, isLatest) {
  const draft = structuredClone(record); // giữ cả hiệp đang ghi 0, để thứ tự hiệp trên trang không lệch
  const canEdit = draft.entries.some(({ move }) => moves.has(move) && !isForm(moves.get(move)));
  const hasWeights = draft.entries.some(({ move }) => moves.get(move)?.equipment === 'ta');
  const hasSpares = draft.entries.some(({ move, kind }) => moves.has(move) && asksSpare(moves.get(move), kind));
  return {
    html: `<div class="record"><div class="record-news">${newsText(draft, moves)}</div>
      <h2>Đã làm được</h2>${canEdit ? `<p class="fine">Sửa lại cho đúng số bạn đã làm. Ghi 0 nếu bỏ hiệp đó.${hasWeights ? ' Cầm hai quả tạ thì ghi cân nặng của một quả.' : ''}${hasSpares ? ' "Dư" là số lần bạn thấy còn làm thêm được, bỏ trống cũng được.' : ''}</p>` : ''}
      <ul class="entries">${draft.entries.map((entry, place) => entryRow(entry, place, moves)).join('')}</ul>
      <p class="save-note" role="status"></p>
      <div class="record-next">${isLatest ? nextText(draft, moves) : ''}</div></div>`,
    ready(root) {
      bindSetEditors(root, (row, change) => {
        const [place, index] = row.dataset.set.split('-');
        Object.assign(draft.entries[place].sets[index], change);
        root.querySelector('.save-note').textContent = saveRecord(draft) ? '' : NOT_SAVED;
        dropSession(draft.id); // số vừa sửa là số cuối, tập tiếp buổi dở sẽ ghi đè lên
        root.querySelector('.record-news').innerHTML = newsText(draft, moves);
        if (isLatest) root.querySelector('.record-next').innerHTML = nextText(draft, moves);
      });
    },
  };
}

export const saveProblem = saved => (saved ? '' : `<p class="caution warn">${NOT_SAVED}</p>`);

/** Trang một buổi trong nhật ký. */
export async function recordPage(id) {
  const plans = await loadPlans(), record = findRecord(id);
  if (!record) return { title: 'Nhật ký', html: '<div class="about"><h1>Không tìm thấy buổi tập này</h1><p><a href="#nhat-ky">Về nhật ký</a></p></div>' };
  const editor = recordEditor(record, plans.moves, journal.at(-1).id === id);
  return {
    title: titleOf(record),
    html: `<div class="compose"><header class="compose-head"><a class="back" href="#nhat-ky" aria-label="Về nhật ký">${icons.back}</a><h1>${esc(titleOf(record))}</h1></header>
      <p class="sum">${DAY_NAMES[weekdayOf(record.date)]}, ${dayMonth(record.date)}/${dateOf(record.date).getFullYear()}. ${recordTime(record)}.</p>
      ${editor.html}<div class="compose-end"><button type="button" class="delete">Xoá buổi này</button></div></div>`,
    ready(root) {
      editor.ready(root);
      root.querySelector('.delete').addEventListener('click', ({ target }) => {
        if (!target.classList.contains('sure')) {
          target.classList.add('sure');
          target.textContent = 'Bấm lần nữa để xoá';
          return;
        }
        removeRecord(id);
        dropSession(id);
        location.replace('#nhat-ky');
      });
    },
  };
}
