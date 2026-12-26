const KEY = 'tap-dung';
const DEFAULTS = { mirror: false, slow: false, muscles: true, layer: null, sound: true, section: 'bat-doan-cam' };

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
