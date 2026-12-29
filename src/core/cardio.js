import { addDays, isDate, today } from './dates.js';

const KEY = 'tap-dung-van-dong';
const MOST = 3000;
export const MINUTES = [1, 600]; // số phút của một lần ghi
export const GOAL = 150, HARD_COUNTS = 2; // WHO 2020: 150 đến 300 phút vừa sức mỗi tuần, một phút nặng tính bằng hai phút vừa sức
/** hard: mức sức điền sẵn khi chọn loại này. */
export const TYPES = [
  { id: 'di-bo', name: 'Đi bộ', hard: false }, { id: 'chay', name: 'Chạy bộ', hard: true }, { id: 'dap-xe', name: 'Đạp xe', hard: false },
  { id: 'boi', name: 'Bơi', hard: false }, { id: 'khac', name: 'Hoạt động khác', hard: false },
];

/** Chỉ giữ phần đúng kiểu, ngày cũ trước. */
export function cleanCardio(raw) {
  const seen = new Set(), [low, high] = MINUTES;
  return (Array.isArray(raw) ? raw : []).filter(item => typeof item?.id === 'string' && /^[a-z0-9]+$/.test(item.id) && isDate(item.date) && Number.isFinite(item.minutes) && !seen.has(item.id) && seen.add(item.id)).map(item => ({
    id: item.id, date: item.date, type: TYPES.some(({ id }) => id === item.type) ? item.type : 'khac', minutes: Math.min(high, Math.max(low, Math.round(item.minutes))), hard: item.hard === true,
  })).sort((a, b) => a.date.localeCompare(b.date)).slice(-MOST);
}

function read() {
  try { return cleanCardio(JSON.parse(localStorage.getItem(KEY))); } catch { return []; }
}

/** Các lần đi bộ, chạy, đạp xe người dùng tự ghi. */
export let cardio = read();

/** Trả về false nếu máy không cho lưu. */
export function saveCardio(list) {
  cardio = cleanCardio(list);
  try { localStorage.setItem(KEY, JSON.stringify(cardio)); return true; } catch { return false; }
}

export const addCardio = item => saveCardio([...cardio, { ...item, id: Date.now().toString(36) }]);
export const removeCardio = id => saveCardio(cardio.filter(item => item.id !== id));
export const cardioOn = date => cardio.filter(item => item.date === date);

/** Số phút 7 ngày tính tới `end`: moderate là phút vừa sức, hard là phút nặng, total đã quy về phút vừa sức. */
export function weekMinutes(list, end = today()) {
  const start = addDays(end, -6), sum = isHard => list.filter(({ date, hard }) => date >= start && date <= end && hard === isHard).reduce((all, { minutes }) => all + minutes, 0);
  const moderate = sum(false), hard = sum(true);
  return { moderate, hard, total: moderate + hard * HARD_COUNTS };
}
