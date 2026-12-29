// Đưa lịch tập tuần sang ứng dụng lịch của điện thoại, để có nhắc giờ mà app không cần máy chủ.
import { addDays, today, weekdayOf } from './dates.js';

const CODES = ['MO', 'TU', 'WE', 'TH', 'FR', 'SA', 'SU'];
export const BEFORE = [0, 10, 15, 30, 60]; // nhắc trước bao nhiêu phút
export const isTime = text => /^([01]\d|2[0-3]):[0-5]\d$/.test(text);

const pad = number => String(number).padStart(2, '0');
const escape = text => text.replace(/[\\;,]/g, '\\$&').replace(/\n/g, '\\n');
const stamp = (date, time) => `${date.replaceAll('-', '')}T${time.replace(':', '')}00`;

/** Dòng của file lịch không được quá 75 byte, dài hơn thì xuống dòng và lùi một dấu cách. */
function fold(line) {
  const out = [];
  let part = '', size = 0;
  for (const char of line) {
    const bytes = new TextEncoder().encode(char).length;
    if (size + bytes > 74) { out.push(part); part = ' '; size = 1; }
    part += char; size += bytes;
  }
  return [...out, part].join('\r\n');
}

/** Giờ kết thúc. Tập qua nửa đêm thì sang ngày sau. */
function endOf(date, time, minutes) {
  const [hour, minute] = time.split(':').map(Number), all = hour * 60 + minute + minutes;
  return stamp(addDays(date, Math.floor(all / 1440)), `${pad(Math.floor(all / 60) % 24)}:${pad(all % 60)}`);
}

/** Ngày gần nhất tính từ hôm nay rơi vào thứ này. Hôm nay mà đã qua giờ tập thì lấy tuần sau. */
export function firstDate(day, time, now = new Date()) {
  const from = today(now), by = (day - weekdayOf(from) + 7) % 7;
  return addDays(from, by || time > `${pad(now.getHours())}:${pad(now.getMinutes())}` ? by : 7);
}

/** Múi giờ ở dạng "+0700". */
const offsetOf = now => { const by = -now.getTimezoneOffset(); return `${by < 0 ? '-' : '+'}${pad(Math.floor(Math.abs(by) / 60))}${pad(Math.abs(by) % 60)}`; };

/**
 * File lịch .ics: mỗi thứ có bài là một sự kiện lặp hằng tuần. days: [{ day: 0 là thứ Hai, title, minutes }].
 * UID cố định theo thứ, nên mở lại file mới thì ứng dụng lịch thay sự kiện cũ chứ không thêm trùng.
 */
export function calendarFile(days, { time, before, link, zone, now = new Date() }) {
  const offset = offsetOf(now), made = now.toISOString().replace(/[-:]|\.\d+/g, '');
  const events = days.flatMap(({ day, title, minutes }) => {
    const date = firstDate(day, time, now);
    return ['BEGIN:VEVENT', `UID:tap-dung-${CODES[day].toLowerCase()}@tap-dung`, `DTSTAMP:${made}`, `SEQUENCE:${Math.floor(now / 60000)}`,
      `DTSTART;TZID=${zone}:${stamp(date, time)}`, `DTEND;TZID=${zone}:${endOf(date, time, minutes)}`, `RRULE:FREQ=WEEKLY;BYDAY=${CODES[day]}`,
      `SUMMARY:${escape(`Tập: ${title}`)}`, `DESCRIPTION:${escape(`Mở app: ${link}`)}`,
      'BEGIN:VALARM', 'ACTION:DISPLAY', `DESCRIPTION:${escape(`Tập: ${title}`)}`, `TRIGGER:-PT${before}M`, 'END:VALARM', 'END:VEVENT'];
  });
  return `${['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//Tap Dung//Lich tap//VI', 'CALSCALE:GREGORIAN', 'METHOD:PUBLISH',
    'BEGIN:VTIMEZONE', `TZID:${zone}`, 'BEGIN:STANDARD', 'DTSTART:19700101T000000', `TZOFFSETFROM:${offset}`, `TZOFFSETTO:${offset}`, 'END:STANDARD', 'END:VTIMEZONE',
    ...events, 'END:VCALENDAR'].map(fold).join('\r\n')}\r\n`;
}

/** Đường dẫn mở sẵn một sự kiện lặp hằng tuần trong Google Calendar, người dùng bấm Lưu. Một sự kiện cho mọi ngày tập, nên không ghi được tên bài từng ngày. */
export function googleLink(days, { time, link, zone, now = new Date() }) {
  const date = days.map(({ day }) => firstDate(day, time, now)).sort()[0], minutes = Math.max(...days.map(item => item.minutes));
  return `https://calendar.google.com/calendar/render?${new URLSearchParams({
    action: 'TEMPLATE', text: 'Tập theo lịch Tập Đúng', details: `Mở app: ${link}`, ctz: zone,
    dates: `${stamp(date, time)}/${endOf(date, time, minutes)}`, recur: `RRULE:FREQ=WEEKLY;BYDAY=${days.map(({ day }) => CODES[day]).join(',')}`,
  })}`;
}
