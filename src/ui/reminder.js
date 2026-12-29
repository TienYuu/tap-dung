import { prefs, setPref } from '../core/prefs.js';
import { BEFORE, calendarFile, googleLink, isTime } from '../core/reminder.js';
import { minutesOf, wrapOf } from '../core/warmup.js';
import { secondsOf, titleOf } from '../core/workouts.js';
import { icons } from './icons.js';

const FILE = 'tap-dung-lich-tap.ics';

/** Số phút của cả buổi, kể cả khởi động và giãn cơ đang bật. */
function minutesFor(workouts, moves) {
  return Math.max(5, Math.round(workouts.reduce((sum, workout) => {
    const { warm, stretch } = wrapOf(workout, moves);
    return sum + secondsOf(workout, moves) / 60 + (prefs.warmup && warm.length ? minutesOf(warm, 'warm') : 0) + (prefs.stretch && stretch.length ? minutesOf(stretch, 'stretch') : 0);
  }, 0)));
}

/** Phần nhắc giờ tập ở trang Lịch tập. */
export const reminderView = () => `<section class="group remind"><h2>Nhắc giờ tập</h2><p>App không tự nhắc được khi đang đóng, nên nhờ ứng dụng lịch trên điện thoại nhắc giúp.</p>
  <div class="fields"><label class="field">Giờ tập<input type="time" name="remindAt" value="${prefs.remindAt}" required></label>
    <label class="field">Nhắc trước<select name="remindBefore">${BEFORE.map(minutes => `<option value="${minutes}"${minutes === prefs.remindBefore ? ' selected' : ''}>${minutes ? `${minutes} phút` : 'Đúng giờ'}</option>`).join('')}</select></label></div>
  <button type="button" class="chain" data-remind="file">${icons.calendar}<span>Tải file lịch</span></button><button type="button" class="chain plain" data-remind="google">${icons.calendar}<span>Mở Google Calendar</span></button>
  <p class="remind-note" role="status"></p>
  <p class="fine">File lịch ghi tên bài từng ngày và nhắc đúng số phút bạn chọn: tải xong thì mở file bằng ứng dụng lịch. Nếu máy không mở được file, bấm Mở Google Calendar rồi bấm Lưu. Cách này nhắc theo cài đặt của Google. Đổi lịch tập thì làm lại, ngày nào bỏ thì xoá tay trong ứng dụng lịch.</p></section>`;

/** plansOn(thứ): các bài của ngày đó. */
export function bindReminder(root, plansOn, moves) {
  const box = root.querySelector('.remind');
  box.addEventListener('change', ({ target: { name, value } }) => {
    if (name === 'remindAt' && isTime(value)) setPref('remindAt', value);
    else if (name === 'remindBefore') setPref('remindBefore', Number(value));
  });
  box.addEventListener('click', event => {
    const { remind } = event.target.closest('button')?.dataset ?? {}, note = box.querySelector('.remind-note');
    if (!remind) return;
    const days = Array.from({ length: 7 }, (_, day) => ({ day, workouts: plansOn(day) })).filter(({ workouts }) => workouts.length)
      .map(({ day, workouts }) => ({ day, title: workouts.map(titleOf).join(', '), minutes: minutesFor(workouts, moves) }));
    if (!days.length) { note.textContent = 'Lịch chưa có bài nào để nhắc.'; return; }
    const options = { time: prefs.remindAt, before: prefs.remindBefore, link: `${location.origin}${location.pathname}#lich`, zone: Intl.DateTimeFormat().resolvedOptions().timeZone || 'Asia/Ho_Chi_Minh' };
    if (remind === 'google') { open(googleLink(days, options), '_blank', 'noopener'); return; }
    const url = URL.createObjectURL(new Blob([calendarFile(days, options)], { type: 'text/calendar' }));
    Object.assign(document.createElement('a'), { href: url, download: FILE }).click();
    setTimeout(() => URL.revokeObjectURL(url), 10000);
    note.textContent = `Đã tải ${FILE}, có ${days.length} ngày tập. Mở file đó để thêm vào lịch.`;
  });
}
