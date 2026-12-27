// Ngày viết dạng "2026-12-27", theo giờ trên máy.

export const DAY_NAMES = ['Thứ Hai', 'Thứ Ba', 'Thứ Tư', 'Thứ Năm', 'Thứ Sáu', 'Thứ Bảy', 'Chủ Nhật'];

export const isDate = text => /^\d{4}-\d{2}-\d{2}$/.test(text);

export const today = (now = new Date()) => [now.getFullYear(), now.getMonth() + 1, now.getDate()].map(part => String(part).padStart(2, '0')).join('-');

/** Lấy giữa trưa để đổi giờ mùa hè không làm lệch sang ngày khác. */
export const dateOf = text => new Date(`${text}T12:00:00`);

/** 0 là thứ Hai, 6 là Chủ Nhật. */
export const weekdayOf = text => (dateOf(text).getDay() + 6) % 7;

export function addDays(text, count) {
  const date = dateOf(text);
  date.setDate(date.getDate() + count);
  return today(date);
}

/** Bảy ngày của tuần có ngày này, từ thứ Hai. */
export function weekOf(text) {
  const monday = addDays(text, -weekdayOf(text));
  return DAY_NAMES.map((_, i) => addDays(monday, i));
}

/** "27/12" */
export const dayMonth = text => text.split('-').slice(1).reverse().map(Number).join('/');
