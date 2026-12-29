import { addDays, dayMonth, today } from '../core/dates.js';
import { journal } from '../core/journal.js';
import { DAYS, ENOUGH, weekVolume } from '../core/volume.js';
import { icons } from './icons.js';

const ACSM = 'https://acsm.org/resistance-training-guidelines-update-2026/', COUNTING = 'https://sportrxiv.org/index.php/server/preprint/view/460';
const LEFT_OUT = 4; // chưa tập nhiều nhóm hơn mức này thì khỏi kể tên
const seen = { back: 0 }; // đang xem lùi mấy lần 7 ngày

const number = value => value.toLocaleString('vi-VN');

function content(groups, moves) {
  const end = addDays(today(), -seen.back * DAYS), start = addDays(end, 1 - DAYS), sums = weekVolume(journal, moves, end);
  const oldest = journal[0]?.date ?? end, none = groups.filter(({ id }) => !sums.has(id));
  const row = ({ id, name }) => {
    const { sets, days } = sums.get(id) ?? { sets: 0, days: 0 };
    return `<li><a href="#bai-mau/${id}"><span>${name}</span><b>${sets ? `${number(sets)} hiệp<small>${days} ngày</small>` : 'Chưa tập'}</b>
      <i class="volume-bar${sets >= ENOUGH ? ' enough' : ''}" aria-hidden="true"><i style="width:${Math.min(100, sets / ENOUGH * 100)}%"></i></i></a></li>`;
  };
  const note = !sums.size ? 'Không có buổi nào trong 7 ngày này.' : !none.length ? 'Nhóm cơ nào cũng đã được tập.'
    : none.length <= LEFT_OUT ? `Chưa tập: ${none.map(({ name }) => name.toLowerCase()).join(', ')}.` : `Còn ${none.length} nhóm cơ chưa tập.`;
  return `<div class="month"><button type="button" data-back="1" aria-label="7 ngày trước đó"${start <= oldest ? ' disabled' : ''}>${icons.back}</button><h2 role="status">${seen.back ? `${dayMonth(start)} đến ${dayMonth(end)}` : '7 ngày gần nhất'}</h2><button type="button" data-back="-1" aria-label="7 ngày sau đó" class="forward"${seen.back ? '' : ' disabled'}>${icons.back}</button></div>
    <p class="sum">Số hiệp theo nhóm cơ. ${note}</p>${sums.size ? `<ul class="volume-list">${groups.map(row).join('')}</ul>
    <p class="fine">Thanh đầy là ${ENOUGH} hiệp, mức <a href="${ACSM}" target="_blank" rel="noopener">ACSM gợi ý (tiếng Anh)</a> cho mỗi nhóm cơ một tuần khi muốn tăng cơ. Chỉ muốn giữ sức khoẻ thì ít hơn vẫn có ích. Hiệp dùng nhóm cơ đó làm phụ <a href="${COUNTING}" target="_blank" rel="noopener">tính nửa hiệp (tiếng Anh)</a>. Bấm một nhóm cơ để xem bài mẫu.</p>` : ''}`;
}

/** Số hiệp mỗi nhóm cơ trong 7 ngày, nằm đầu trang Tiến bộ. */
export const volumeView = (groups, moves) => `<section class="volume" aria-label="Số hiệp mỗi nhóm cơ">${content(groups, moves)}</section>`;

export function bindVolume(root, groups, moves) {
  const box = root.querySelector('.volume');
  box?.addEventListener('click', event => {
    const back = event.target.closest('[data-back]')?.dataset.back;
    if (!back) return;
    seen.back = Math.max(0, seen.back + Number(back));
    box.innerHTML = content(groups, moves);
    (box.querySelector(`[data-back="${back}"]:not(:disabled)`) ?? box.querySelector('[data-back]:not(:disabled)'))?.focus({ preventScroll: true });
  });
}
