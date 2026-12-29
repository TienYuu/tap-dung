const KEY = 'tap-dung';
const DEFAULTS = { mirror: false, slow: false, muscles: true, layer: null, clothes: true, sound: true, warmup: true, stretch: true, remindAt: '18:00', remindBefore: 15, section: 'bat-doan-cam' };

const read = () => {
  try { return { ...DEFAULTS, ...JSON.parse(localStorage.getItem(KEY) ?? '{}') }; } catch { return { ...DEFAULTS }; }
};

export const prefs = read();
export function setPref(name, value) {
  prefs[name] = value;
  try { localStorage.setItem(KEY, JSON.stringify(prefs)); } catch { /* chế độ riêng tư: chỉ nhớ tới khi đóng app */ }
}

/** Lớp người mẫu cho một bài: 'skin' hoặc 'muscles'. Chưa chọn lần nào thì bài có ghi nhóm cơ (calisthenics) xem lớp cơ, bài dưỡng sinh và võ thuật xem lớp da. */
export const layerFor = move => prefs.layer ?? (move.muscles ? 'muscles' : 'skin');

/** Quần áo luyện công chỉ dành cho bài dưỡng sinh và võ thuật, và chỉ thấy ở lớp da. */
export const hasClothes = move => !move.muscles;
export const isDressed = move => hasClothes(move) && prefs.clothes;

/** Bấm nút Áo: đang xem lớp cơ thì chuyển sang lớp da và mặc vào, đang ở lớp da thì mặc hoặc cởi. */
export function toggleClothes(move) {
  if (layerFor(move) === 'skin') { setPref('clothes', !prefs.clothes); return; }
  setPref('layer', 'skin');
  setPref('clothes', true);
}
