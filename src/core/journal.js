import { isDate, today } from './dates.js';

const KEY = 'tap-dung-nhat-ky';
const MOST = 3000; // số buổi giữ lại, khoảng 3 MB
/** Giới hạn khi ghi số đã làm. 0 nghĩa là không làm hiệp đó. */
export const DONE_LIMITS = { reps: [0, 999], time: [0, 7200], kg: [0, 500] };

/** Số lần thấy còn làm thêm được sau một hiệp. Số cuối nghĩa là từ chừng đó trở lên. */
export const SPARES = [0, 1, 2, 3, 4];

const isNumber = value => typeof value === 'number' && Number.isFinite(value);
const isId = value => typeof value === 'string' && /^[a-z0-9-]+$/.test(value);
const within = (value, [low, high]) => Math.min(high, Math.max(low, value));

export const cleanAmount = (value, kind) => within(Math.round(value), DONE_LIMITS[kind]);
/** Không cầm tạ thì là null. */
export const cleanKg = value => (isNumber(value) && value > 0 ? within(Math.round(value * 100) / 100, DONE_LIMITS.kg) : null);

function cleanEntry(raw) {
  if (!isId(raw?.move)) return null;
  const kind = raw.kind === 'time' ? 'time' : 'reps';
  const sets = (Array.isArray(raw.sets) ? raw.sets : []).filter(set => isNumber(set?.amount) && set.amount > 0).slice(0, 400)
    .map(set => ({ amount: cleanAmount(set.amount, kind), kg: cleanKg(set.kg), ...(kind === 'reps' && SPARES.includes(set.spare) && { spare: set.spare }) }));
  return sets.length ? { move: raw.move, kind, sets } : null;
}

/** Chỉ giữ phần đúng kiểu. Hiệp ghi 0 và buổi không có hiệp nào thì bỏ. */
export function cleanJournal(raw) {
  const seen = new Set();
  return (Array.isArray(raw) ? raw : []).filter(item => isId(item?.id) && isDate(item.date) && !seen.has(item.id) && seen.add(item.id)).map(item => ({
    id: item.id,
    date: item.date,
    workout: isId(item.workout) ? item.workout : '',
    name: typeof item.name === 'string' ? item.name.slice(0, 60) : '',
    seconds: isNumber(item.seconds) ? within(Math.round(item.seconds), [0, 86400]) : 0,
    total: isNumber(item.total) ? within(Math.round(item.total), [0, 9999]) : 0,
    entries: (Array.isArray(item.entries) ? item.entries : []).map(cleanEntry).filter(Boolean),
  })).filter(item => item.entries.length).sort((a, b) => a.date.localeCompare(b.date)).slice(-MOST);
}

function read() {
  try { return cleanJournal(JSON.parse(localStorage.getItem(KEY))); } catch { return []; }
}

/** Các buổi đã tập, cũ trước mới sau. */
export let journal = read();

/** Trả về false nếu máy không cho lưu. */
export function saveJournal(list) {
  journal = cleanJournal(list);
  try { localStorage.setItem(KEY, JSON.stringify(journal)); return true; } catch { return false; }
}

export const findRecord = id => journal.find(item => item.id === id);
export const recordsOn = date => journal.filter(item => item.date === date);
export const removeRecord = id => saveJournal(journal.filter(item => item.id !== id));
/** Ghi một buổi. Buổi đã có thì thay tại chỗ, để thứ tự trong ngày không đổi. */
export const saveRecord = record => saveJournal(findRecord(record.id) ? journal.map(item => (item.id === record.id ? record : item)) : [...journal, record]);
export const doneSets = record => record.entries.reduce((sum, entry) => sum + entry.sets.length, 0);

/** Buổi tập ở dạng để ghi vào nhật ký. Các hiệp của cùng một động tác gộp lại, dù tập xoay vòng. Khởi động và giãn cơ không ghi. */
export function recordOf(session, { id, name }, date = today()) {
  const entries = new Map();
  session.sets.forEach(({ move, kind, part }, i) => {
    const done = session.log[i], key = `${move} ${kind}`;
    if (!done || part) return;
    if (!entries.has(key)) entries.set(key, { move, kind, sets: [] });
    entries.get(key).sets.push({ ...done });
  });
  return { id: session.entry, date: findRecord(session.entry)?.date ?? date, workout: id, name, seconds: Math.round(session.spent), total: session.total, entries: [...entries.values()] };
}
