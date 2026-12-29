import { cardio, cardioOn } from '../core/cardio.js';
import { addDays, dateOf, DAY_NAMES, dayMonth, today, weekdayOf } from '../core/dates.js';
import { doneSets, journal, recordsOn } from '../core/journal.js';
import { loadPlans } from '../core/plans.js';
import { titleOf } from '../core/workouts.js';
import { bindCardio, cardioRow, cardioView } from './cardio.js';
import { esc } from './html.js';
import { icons } from './icons.js';
import { nav, planNav } from './nav.js';
import { recordTime } from './record.js';

const SHORT = ['T2', 'T3', 'T4', 'T5', 'T6', 'T7', 'CN'];
const seen = { month: '', date: '' }; // giữ để mở một buổi rồi quay lại vẫn ở đúng tháng

const monthOf = date => date.slice(0, 7);
const moveMonth = (month, by) => monthOf(addDays(`${month}-15`, by * 30)); // từ giữa tháng nhảy 30 ngày luôn rơi vào tháng kề
const monthName = month => `Tháng ${Number(month.slice(5))}, ${month.slice(0, 4)}`;

function calendar(month) {
  const first = `${month}-01`, days = new Date(dateOf(first).getFullYear(), dateOf(first).getMonth() + 1, 0).getDate(), now = today();
  const cells = Array.from({ length: days }, (_, i) => {
    const date = addDays(first, i), count = recordsOn(date).length + cardioOn(date).length;
    return `<button type="button" data-date="${date}" class="${count ? 'trained' : ''}" aria-pressed="${date === seen.date}"${date === now ? ' aria-current="date"' : ''} aria-label="${DAY_NAMES[weekdayOf(date)]} ${dayMonth(date)}, ${count ? `${count} lần vận động` : 'không tập'}"${i ? '' : ` style="grid-column:${weekdayOf(first) + 1}"`}${date > now ? ' disabled' : ''}>${i + 1}</button>`;
  });
  return `<div class="month"><button type="button" data-month="-1" aria-label="Tháng trước">${icons.back}</button><h2 role="status">${monthName(month)}</h2><button type="button" data-month="1" aria-label="Tháng sau" class="forward"${month >= monthOf(now) ? ' disabled' : ''}>${icons.back}</button></div>
    <div class="calendar">${SHORT.map(name => `<span aria-hidden="true">${name}</span>`).join('')}${cells.join('')}</div>`;
}

function monthSum(month) {
  const list = journal.filter(item => monthOf(item.date) === month);
  const active = cardio.filter(item => monthOf(item.date) === month).reduce((sum, item) => sum + item.minutes, 0), more = active ? ` Đi bộ, chạy, đạp xe: ${active} phút.` : '';
  if (!list.length) return `<p class="sum">Tháng này chưa có buổi tập nào trong app.${more}</p>`;
  const minutes = Math.round(list.reduce((sum, item) => sum + item.seconds, 0) / 60);
  return `<p class="sum">${list.length} buổi trong ${new Set(list.map(item => item.date)).size} ngày, ${minutes} phút, ${list.reduce((sum, item) => sum + doneSets(item), 0)} hiệp.${more}</p>`;
}

function records(moves) {
  const pick = list => list.filter(({ date }) => (seen.date ? date === seen.date : monthOf(date) === seen.month));
  const shown = [...pick(journal), ...pick(cardio)].sort((a, b) => a.date.localeCompare(b.date)).toReversed();
  const names = record => [...new Set(record.entries.map(({ move }) => moves.get(move)?.name).filter(Boolean))].join(', ');
  const title = seen.date ? `${DAY_NAMES[weekdayOf(seen.date)]}, ${dayMonth(seen.date)}` : 'Các buổi trong tháng';
  if (!shown.length) return seen.date ? `<h2>${title}</h2><p class="sum">Không có buổi nào.</p>` : '';
  return `<h2>${title}</h2><ul class="past">${shown.map(record => record.type ? cardioRow(record) : `<li><a href="#nhat-ky/${record.id}"><b>${dayMonth(record.date)}</b><span><strong>${esc(titleOf(record))}</strong>${recordTime(record)}<small>${esc(names(record))}</small></span></a></li>`).join('')}</ul>`;
}

/** Nhật ký theo tháng. Bấm một ngày thì chỉ hiện các buổi của ngày đó, bấm lần nữa thì hiện lại cả tháng. */
export async function journalPage() {
  const { moves } = await loadPlans();
  seen.month ||= monthOf(today());
  const content = () => `${calendar(seen.month)}${monthSum(seen.month)}<section class="day" aria-live="polite">${records(moves)}</section>`;
  const intro = journal.length ? '' : '<p class="lead">Tập một bài bất kỳ, app sẽ tự ghi lại ở đây: số lần, mức tạ và thời gian.</p>';
  return {
    title: 'Nhật ký',
    html: `<div class="home"><header class="home-head"><h1>Nhật ký</h1></header>${planNav('journal')}${cardioView()}${intro}<div class="journal">${content()}</div></div>${nav('plan')}`,
    ready(root) {
      const box = root.querySelector('.journal');
      bindCardio(root, date => {
        if (date) Object.assign(seen, { month: monthOf(date), date: '' });
        box.innerHTML = content();
      });
      box.addEventListener('click', event => {
        const { date, month } = event.target.closest('button')?.dataset ?? {};
        if (!date && !month) return;
        if (month) Object.assign(seen, { month: moveMonth(seen.month, Number(month)), date: '' });
        else seen.date = seen.date === date ? '' : date;
        box.innerHTML = content();
        box.querySelector(month ? `[data-month="${month}"]` : `[data-date="${date}"]`).focus({ preventScroll: true });
      });
    },
  };
}
