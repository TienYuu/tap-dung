import { picture } from '../core/data.js';
import { prefs, setPref } from '../core/prefs.js';
import { minutesOf, wrapOf } from '../core/warmup.js';
import { esc } from './html.js';

const PARTS = [
  { part: 'warm', pref: 'warmup', name: 'Khởi động', when: 'trước bài' },
  { part: 'stretch', pref: 'stretch', name: 'Giãn cơ', when: 'sau bài' },
];

/** Hai phần app tự ghép vào đầu và cuối bài, mỗi phần có nút bật tắt. Bài không cần ghép thì trống. */
export function wrapView(workout, moves) {
  const wrap = workout.items.length ? wrapOf(workout, moves) : { warm: [], stretch: [] };
  const rows = PARTS.filter(({ part }) => wrap[part].length).map(({ part, pref, name, when }) => {
    const list = wrap[part], on = prefs[pref];
    return `<li${on ? '' : ' class="off"'}><button type="button" role="switch" data-wrap="${pref}" aria-checked="${on}"><span><b>${name}</b>${on ? `${list.length} động tác, khoảng ${minutesOf(list, part)} phút, ${when}` : 'Đang tắt'}</span><i></i></button>
      ${on ? `<div class="wrap-moves">${list.map(move => `<a href="#${move.id}"><img src="${picture.cover(move.id)}" alt="" width="480" height="560" loading="lazy"><span>${esc(move.name)}</span></a>`).join('')}</div>` : ''}</li>`;
  });
  return rows.length ? `<h2>App tự ghép thêm</h2><p class="fine">Chọn theo nhóm cơ của bài này. Đang tập vẫn bỏ qua được.</p><ul>${rows.join('')}</ul>` : '';
}

/** Bấm nút bật tắt thì nhớ cho mọi bài, rồi gọi show để vẽ lại. */
export function bindWrap(root, show) {
  root.addEventListener('click', event => {
    const button = event.target.closest('[data-wrap]');
    if (!button) return;
    const { wrap } = button.dataset;
    setPref(wrap, !prefs[wrap]);
    show();
    root.querySelector(`[data-wrap=${wrap}]`)?.focus();
  });
}
